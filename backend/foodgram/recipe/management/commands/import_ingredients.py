import csv
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from recipe.models import Ingredient

# Корень проекта (содержит папку data/ и backend/).
PROJECT_ROOT = Path(__file__).resolve().parents[5]
DEFAULT_CSV = PROJECT_ROOT / "data" / "ingredients.csv"


class Command(BaseCommand):
    """Импорт ингредиентов из CSV-файла формата: название,единица_измерения."""

    help = (
        "Импортирует ингредиенты из CSV-файла "
        "(колонки: name, measurement_unit; без заголовка)."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--path",
            type=Path,
            default=DEFAULT_CSV,
            help=(
                "Путь к CSV-файлу (по умолчанию "
                f"{DEFAULT_CSV})."
            ),
        )
        parser.add_argument(
            "--update",
            action="store_true",
            help="Обновлять единицу измерения у уже существующих ингредиентов.",
        )

    def handle(self, *args, **options):
        csv_path: Path = options["path"]
        update_units: bool = options["update"]

        if not csv_path.exists() or not csv_path.is_file():
            raise CommandError(f"Файл не найден: {csv_path}")

        rows = self._read_rows(csv_path)

        if not rows:
            raise CommandError("В файле нет ни одной строки с данными.")

        names = [name for name, _ in rows]

        # Один запрос на все уже существующие ингредиенты.
        existing = {
            ingredient.name: ingredient
            for ingredient in Ingredient.objects.filter(name__in=names)
        }

        # Создаём только отсутствующие.
        new_items = [
            Ingredient(name=name, measurement_unit=unit)
            for name, unit in rows
            if name not in existing
        ]
        created_count = 0
        if new_items:
            created_count = len(
                Ingredient.objects.bulk_create(
                    new_items, ignore_conflicts=True
                )
            )

        # Обновляем единицы измерения у существующих (только при --update).
        updated_count = 0
        if update_units:
            to_update = []
            for name, unit in rows:
                ingredient = existing.get(name)
                if ingredient is None:
                    continue
                if ingredient.measurement_unit != unit:
                    ingredient.measurement_unit = unit
                    to_update.append(ingredient)
            if to_update:
                updated_count = len(
                    Ingredient.objects.bulk_update(
                        to_update, ["measurement_unit"]
                    )
                )

        skipped_count = len(rows) - created_count - updated_count

        self.stdout.write(self.style.SUCCESS(
            f"Импорт завершён: {csv_path}\n"
            f"  прочитано строк:   {len(rows)}\n"
            f"  создано:           {created_count}\n"
            f"  обновлено:         {updated_count}\n"
            f"  уже существовало:  {skipped_count}\n"
        ))

    @staticmethod
    def _read_rows(csv_path: Path):
        """Читает пары (name, measurement_unit), отбрасывая пустые строки."""
        rows = []
        try:
            # utf-8-sig автоматически убирает BOM, если он есть.
            with open(csv_path, encoding="utf-8-sig", newline="") as f:
                for line_no, row in enumerate(csv.reader(f), start=1):
                    if not row or not any(cell.strip() for cell in row):
                        continue
                    if len(row) < 2 or not row[0].strip() or not row[1].strip():
                        raise CommandError(
                            f"Строка {line_no} некорректна: "
                            f"ожидается 2 колонки, получено {len(row)}: {row}"
                        )
                    rows.append((row[0].strip(), row[1].strip()))
        except UnicodeDecodeError as exc:
            raise CommandError(f"Не удалось прочитать файл как UTF-8: {exc}")
        return rows

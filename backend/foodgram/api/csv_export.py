import csv


def export_ingredients_to_csv(aggregated):
    """Собирает CSV-строку со списком ингредиентов.

    Возвращает готовое содержимое CSV-файла (str), а не HttpResponse.
    Принимает QuerySet из RecipeIngredient.objects.values() +
    annotate(total_amount=Sum('amount')).
    """
    import io

    buffer = io.StringIO()
    writer = csv.writer(buffer)

    writer.writerow(['Название', 'Единица измерения', 'Количество'])

    for row in aggregated:
        writer.writerow([
            row['ingredients__name'],
            row['ingredients__measurement_unit'],
            row['total_amount'],
        ])

    return buffer.getvalue()

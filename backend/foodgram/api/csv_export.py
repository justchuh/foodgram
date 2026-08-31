import csv

from django.http import HttpResponse


def export_ingredients_to_csv(aggregated):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = (
        'attachment; filename="shopping_cart.csv"'
    )
    response.write('\ufeff')  

    writer = csv.writer(response)
    writer.writerow(['Название', 'Единица измерения', 'Количество'])

    for row in aggregated:
        writer.writerow([
            row['ingredients__name'],
            row['ingredients__measurement_unit'],
            row['total_amount'],
        ])
    return response
 
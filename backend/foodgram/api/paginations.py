from recipe.constants import PAGINATE_MAX_PAGE_SIZE, PAGINATE_PAGE_SIZE
from rest_framework.pagination import PageNumberPagination


class LimitPageNumberPaginations(PageNumberPagination):
    page_size = PAGINATE_PAGE_SIZE
    page_size_query_param = 'limit'
    max_page_size = PAGINATE_MAX_PAGE_SIZE

"""
News views — news listing and detail pages.
"""
import math
from django.shortcuts import render
from django.http import Http404
from database.repositories.content import NewsRepository

PER_PAGE = 15


def news_list(request):
    """News listing with type filters and pagination."""
    news_type = request.GET.get('type', '')
    total = NewsRepository.count_published(news_type=news_type or None)

    try:
        page = max(1, int(request.GET.get('page', 1)))
    except (ValueError, TypeError):
        page = 1
    total_pages = max(1, math.ceil(total / PER_PAGE))
    page = min(page, total_pages)
    skip = (page - 1) * PER_PAGE

    page_range = []
    for p in range(1, total_pages + 1):
        if p == 1 or p == total_pages or abs(p - page) <= 2:
            page_range.append(p)
        elif page_range and page_range[-1] != '...':
            page_range.append('...')

    news = NewsRepository.published(skip=skip, limit=PER_PAGE, news_type=news_type or None)

    context = {
        'active_nav': 'news',
        'news_items': news,
        'total': total,
        'selected_type': news_type,
        'news_types': NewsRepository.TYPES,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'news/list.html', context)


def news_detail(request, news_id):
    """Single news item detail page."""
    item = NewsRepository.find_by_id(news_id)
    if not item or item.get('status') != 'published':
        raise Http404("News item not found")

    context = {
        'active_nav': 'news',
        'item': item,
    }
    return render(request, 'news/detail.html', context)

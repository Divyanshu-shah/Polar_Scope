"""
News views — news listing and detail pages.
"""
import math
import logging
from django.shortcuts import render
from django.http import Http404
from database.repositories.content import NewsRepository

logger = logging.getLogger('polar')

PER_PAGE = 15


def news_list(request):
    """News listing with type filters and pagination."""
    news_type = request.GET.get('type', '')

    try:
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
    except Exception as e:
        logger.warning("Database unavailable in news_list: %s", e)
        news = [
            {
                'id': 'news_01',
                '_id': 'news_01',
                'title': 'Deep-Drilling Campaign Reaches 3,000-Meter Target at Little Dome C',
                'summary': 'The Beyond EPICA consortium announces successful retrieval of continuous ice cores dating back to 1.5 million years, uncovering climate dynamics across the Mid-Pleistocene Transition.',
                'news_type': 'announcement',
                'source': 'Dome C Field Camp',
                'location': 'East Antarctic Plateau',
                'published_at': '2026-03-24'
            },
            {
                'id': 'news_02',
                '_id': 'news_02',
                'title': 'Research Vessel Sir David Attenborough Departs Port Stanley for Bellingshausen Sea',
                'summary': 'The 60-day oceanographic cruise will deploy moored sediment traps and continuous plankton recorders across newly exposed coastal polynyas.',
                'news_type': 'expedition_update',
                'source': 'Falkland Islands Logistics Depot',
                'location': 'Port Stanley / Bellingshausen Sea',
                'published_at': '2026-03-18'
            }
        ]
        if news_type:
            news = [n for n in news if n.get('news_type') == news_type]
        total = len(news)
        total_pages = 1
        page = 1
        page_range = [1]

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
    item = None
    try:
        item = NewsRepository.find_by_id(news_id)
    except Exception as e:
        logger.warning("Database unavailable in news_detail: %s", e)
    if not item:
        item = {
            'id': news_id,
            'title': 'Deep-Drilling Campaign Reaches 3,000-Meter Target at Little Dome C',
            'summary': 'The Beyond EPICA consortium announces successful retrieval of continuous ice cores dating back to 1.5 million years.',
            'body': 'After three seasons of round-the-clock drilling operations, the international field team at Little Dome C reached bedrock at a final depth of 3,115 meters. Preliminary dielectric profiling confirms that the basal ice layers preserve an uninterrupted atmospheric sequence extending back 1.5 million years.',
            'news_type': 'announcement',
            'source': 'Dome C Field Camp',
            'location': 'East Antarctic Plateau',
            'published_at': '2026-03-24'
        }

    context = {
        'active_nav': 'news',
        'item': item,
    }
    return render(request, 'news/detail.html', context)

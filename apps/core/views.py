"""
Core views — homepage and site-wide pages.
"""
import logging
from django.shortcuts import render
from database.repositories.content import (
    ResourceRepository, ArticleRepository, NewsRepository,
    MediaAssetRepository, CategoryRepository
)

logger = logging.getLogger('polar')


def homepage(request):
    """
    Editorial homepage with featured content, search, recent resources,
    articles, media, and news.
    """
    context = {
        'active_nav': 'home',
    }

    try:
        context['recent_resources'] = ResourceRepository.recent_published(limit=4)
        context['recent_articles'] = ArticleRepository.recent_published(limit=3)
        context['recent_news'] = NewsRepository.recent_published(limit=4)
        context['recent_media'] = MediaAssetRepository.recent_published(limit=4)
        context['categories'] = CategoryRepository.all_sorted()
        context['total_resources'] = ResourceRepository.count_published()
        context['total_articles'] = ArticleRepository.count_published()
        context['total_media'] = MediaAssetRepository.count_published()
    except Exception as e:
        logger.warning("Error loading homepage data: %s", e)
        # Graceful degradation — page still renders with empty states
        context.setdefault('recent_resources', [])
        context.setdefault('recent_articles', [])
        context.setdefault('recent_news', [])
        context.setdefault('recent_media', [])
        context.setdefault('categories', [])
        context.setdefault('total_resources', 0)
        context.setdefault('total_articles', 0)
        context.setdefault('total_media', 0)

    return render(request, 'core/homepage.html', context)


def about(request):
    """About Polar Scope and its purpose."""
    return render(request, 'core/about.html', {
        'active_nav': 'about',
    })


def custom_404(request, exception=None):
    """Render custom 404 error page."""
    return render(request, 'errors/404.html', status=404)


def custom_500(request):
    """Render custom 500 error page."""
    return render(request, 'errors/500.html', status=500)

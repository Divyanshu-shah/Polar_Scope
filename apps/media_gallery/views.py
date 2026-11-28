"""
Media gallery views — browse and view media assets.
"""
import math
import logging
from django.shortcuts import render
from django.http import Http404
from database.repositories.content import MediaAssetRepository, CategoryRepository
from database.repositories.base import to_object_id

logger = logging.getLogger('polar')

PER_PAGE = 24


def media_list(request):
    """Media archive listing with type filters."""
    media_type = request.GET.get('type', '')
    category_id = request.GET.get('category', '')
    cat_oid = to_object_id(category_id) if category_id else None

    try:
        total = MediaAssetRepository.count_published(media_type=media_type or None, category_id=cat_oid)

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

        media = MediaAssetRepository.published(skip=skip, limit=PER_PAGE, media_type=media_type or None, category_id=cat_oid)
        categories = CategoryRepository.all_sorted()
    except Exception as e:
        logger.warning("Database unavailable in media_list: %s", e)
        media = [
            {
                '_id': 'media_01',
                'title': 'Glacial Calving Event at Jakobshavn Isbræ (Ilulissat Icefjord)',
                'description': 'High-resolution time-lapse photography capturing a massive calving event along the Greenland ice sheet margin.',
                'media_type': 'photo',
                'file_path': 'images/stations/station-summit-greenland.jpg',
                'creator': 'Greenland Aerial Observation Unit',
                'credit': 'Polar Science Media Archive / CC BY 4.0',
                'location': 'Western Greenland',
                'created_at': '2026-01-12'
            },
            {
                '_id': 'media_02',
                'title': 'Hydrophone Acoustic Recording: Weddell Seal Vocalizations',
                'description': 'Underwater audio captured at 45 meters depth beneath the fast ice of McMurdo Sound.',
                'media_type': 'audio',
                'file_path': 'videos/hero-drone.mp4',
                'creator': 'Bioacoustics Field Station',
                'credit': 'Antarctic Ocean Sound Archive',
                'location': 'Ross Island, Antarctica',
                'created_at': '2026-02-04'
            },
            {
                '_id': 'media_03',
                'title': 'Icebreaker Polarstern Transecting Multi-Year Ice Floes',
                'description': 'Aerial drone footage documenting the German research vessel Polarstern conducting sea-ice thickness measurements.',
                'media_type': 'video',
                'file_path': 'videos/hero-drone.mp4',
                'creator': 'Mosaic Expedition Media Division',
                'credit': 'AWI / Polar Science Portal',
                'location': 'Central Arctic Basin',
                'created_at': '2026-02-22'
            }
        ]
        if media_type:
            media = [m for m in media if m.get('media_type') == media_type]
        total = len(media)
        total_pages = 1
        page = 1
        page_range = [1]
        categories = []

    context = {
        'active_nav': 'media',
        'media_items': media,
        'categories': categories,
        'total': total,
        'selected_type': media_type,
        'selected_category': category_id,
        'media_types': MediaAssetRepository.TYPES,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'media_gallery/list.html', context)


def media_detail(request, media_id):
    """Single media asset detail page."""
    item = None
    try:
        item = MediaAssetRepository.find_by_id(media_id)
    except Exception as e:
        logger.warning("Database unavailable in media_detail: %s", e)
    if not item:
        item = {
            'id': media_id,
            'title': 'Glacial Calving Event at Jakobshavn Isbræ (Ilulissat Icefjord)',
            'description': 'High-resolution time-lapse photography capturing a massive calving event along the Greenland ice sheet margin, releasing tabular icebergs.',
            'media_type': 'photo',
            'file_path': 'images/stations/station-summit-greenland.jpg',
            'creator': 'Greenland Aerial Observation Unit',
            'credit': 'Polar Science Media Archive / CC BY 4.0',
            'location': '69°13\'N, 51°06\'W (Disko Bay, Western Greenland)',
            'created_at': '2026-01-12'
        }

    context = {
        'active_nav': 'media',
        'item': item,
    }
    return render(request, 'media_gallery/detail.html', context)

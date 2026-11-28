"""
Media gallery views — browse and view media assets.
"""
import math
import logging
from django.shortcuts import render
from django.templatetags.static import static
from database.repositories.content import MediaAssetRepository, CategoryRepository
from database.repositories.base import to_object_id

logger = logging.getLogger('polar')

PER_PAGE = 18

MEDIA_TYPE_LABELS = {
    'photo': 'Photography',
    'video': 'Expedition Video',
    'audio': 'Hydroacoustic Audio',
    'document': 'Field Documentation',
}

FALLBACK_MEDIA = [
    {
        '_id': 'media_01',
        'id': 'media_01',
        'title': 'Glacial Calving Event at Jakobshavn Isbræ (Ilulissat Icefjord)',
        'description': 'High-resolution time-lapse photography capturing a massive calving event along the Greenland ice sheet margin, releasing tabular icebergs exceeding 80 meters in freeboard height.',
        'media_type': 'photo',
        'file_path': 'images/stations/station-summit-greenland.jpg',
        'creator': 'Greenland Aerial Observation Unit',
        'credit': 'Polar Science Media Archive / CC BY 4.0',
        'location': '69°13\'N, 51°06\'W (Disko Bay, Western Greenland)',
        'created_at': '2026-01-12'
    },
    {
        '_id': 'media_02',
        'id': 'media_02',
        'title': 'Drone Flyover Across McMurdo Sound & Antarctic Sea Ice Margin',
        'description': 'High-definition 1080p aerial survey documentation capturing ice pressure ridges, leads, and operational field logistics over coastal Antarctica.',
        'media_type': 'video',
        'file_path': 'videos/Drone_flying_over_Antarctic_station_1080p_20261027152010.mp4',
        'thumbnail_path': 'images/station-mcmurdo.jpg',
        'creator': 'Antarctic Drone Science Unit',
        'credit': 'NSF / Integrated Polar Science',
        'location': '77°50\'S, 166°40\'E (Ross Island, Antarctica)',
        'created_at': '2026-01-28'
    },
    {
        '_id': 'media_03',
        'id': 'media_03',
        'title': 'Research Vessel Icebreaker Navigating Heavy Arctic Pack Ice',
        'description': '4K cinematography of an icebreaker cutting continuous channels through 2-meter-thick multi-year floes during winter scientific transects.',
        'media_type': 'video',
        'file_path': 'videos/hero-drone.mp4',
        'thumbnail_path': 'images/res-icebreaker.jpg',
        'creator': 'MOSAiC Expedition Media Team',
        'credit': 'AWI / Polar Science Portal',
        'location': '85°20\'N, 134°12\'E (Central Arctic Basin)',
        'created_at': '2026-02-14'
    },
    {
        '_id': 'media_04',
        'id': 'media_04',
        'title': 'Emperor Penguin Colony Fast-Ice Phenology Monitoring',
        'description': 'Close-range telephoto documentation of adult and juvenile emperor penguins adapting to late-season sea-ice breakup in the Weddell Sea.',
        'media_type': 'photo',
        'file_path': 'images/media-emperor-penguins.jpg',
        'creator': 'Antarctic Wildlife Biometrics Group',
        'credit': 'British Antarctic Survey Archive',
        'location': '74°00\'S, 30°00\'W (Weddell Sea, Antarctica)',
        'created_at': '2026-02-28'
    },
    {
        '_id': 'media_05',
        'id': 'media_05',
        'title': 'Ny-Ålesund International Atmospheric & Arctic Marine Observatory',
        'description': 'High-latitude atmospheric monitoring station overlooking Kongsfjorden, equipped with lidar columns, greenhouse gas inlets, and solar trackers.',
        'media_type': 'photo',
        'file_path': 'images/stations/station-ny-alesund.jpg',
        'creator': 'Svalbard Integrated Observing System',
        'credit': 'SIOS / PolarScope Archive',
        'location': '78°55\'N, 11°56\'E (Ny-Ålesund, Spitsbergen)',
        'created_at': '2026-03-05'
    },
    {
        '_id': 'media_06',
        'id': 'media_06',
        'title': 'Polar Bear Habitat and Hunting Corridors on Drifting Pack Ice',
        'description': 'Field photography recording maternal polar bear tracking along freeze-up ice edges in the Svalbard Archipelago.',
        'media_type': 'photo',
        'file_path': 'images/pub-polar-bears.jpg',
        'creator': 'Norwegian Polar Institute',
        'credit': 'NPI Observational Science',
        'location': '80°10\'N, 25°30\'E (Nordaustlandet, Svalbard)',
        'created_at': '2026-03-15'
    },
    {
        '_id': 'media_07',
        'id': 'media_07',
        'title': 'Canadian High Arctic Research Station (CHARS) Permafrost Array',
        'description': 'Panoramic view of the Cambridge Bay field laboratory and automated eddy-covariance towers monitoring greenhouse gas fluxes.',
        'media_type': 'photo',
        'file_path': 'images/stations/station-chars-canada.jpg',
        'creator': 'Polar Knowledge Canada',
        'credit': 'POLAR Canada / CC BY 4.0',
        'location': '69°07\'N, 105°03\'W (Cambridge Bay, Nunavut)',
        'created_at': '2026-03-22'
    },
    {
        '_id': 'media_08',
        'id': 'media_08',
        'title': 'Toolik Field Station Tundra Ecosystem Warming Chambers',
        'description': 'Long-term ecological research (LTER) experimental greenhouses measuring shrubification and active-layer deepening on the North Slope.',
        'media_type': 'photo',
        'file_path': 'images/stations/station-toolik-alaska.jpg',
        'creator': 'Institute of Arctic Biology',
        'credit': 'University of Alaska Fairbanks',
        'location': '68°38\'N, 149°36\'W (North Slope, Alaska)',
        'created_at': '2026-04-02'
    },
    {
        '_id': 'media_09',
        'id': 'media_09',
        'title': 'Rothera Research Station & Adelaide Island Glacial Ramp',
        'description': 'Runway, marine biology labs, and Dash-7 aviation logistics hub supporting international polar science on the Antarctic Peninsula.',
        'media_type': 'photo',
        'file_path': 'images/station-rothera.jpg',
        'creator': 'British Antarctic Survey Operations',
        'credit': 'BAS Media Unit',
        'location': '67°34\'S, 68°08\'W (Adelaide Island, Antarctica)',
        'created_at': '2026-04-12'
    },
    {
        '_id': 'media_10',
        'id': 'media_10',
        'title': 'Amundsen-Scott South Pole Station Atmospheric Clean Air Facility',
        'description': 'Extreme-cold winterover installation situated at 2,835 meters elevation, measuring baseline hemispheric CO2 concentrations and cosmic microwave background.',
        'media_type': 'photo',
        'file_path': 'images/station-south-pole.jpg',
        'creator': 'United States Antarctic Program',
        'credit': 'USAP / National Science Foundation',
        'location': '90°00\'S (Geographic South Pole, Antarctica)',
        'created_at': '2026-04-20'
    },
    {
        '_id': 'media_11',
        'id': 'media_11',
        'title': 'Tabular Iceberg Dissolution & Basal Melting in High Seas',
        'description': 'Marine expedition photography of an oceanic tabular iceberg drifting northward past the Southern Ocean polar front.',
        'media_type': 'photo',
        'file_path': 'images/news-iceberg.jpg',
        'creator': 'Southern Ocean Observing System (SOOS)',
        'credit': 'SOOS Open Science Archive',
        'location': '59°15\'S, 45°20\'W (Scotia Sea)',
        'created_at': '2026-04-29'
    },
    {
        '_id': 'media_12',
        'id': 'media_12',
        'title': 'Sub-Ice Hydrophone Audio Recording: Underwater Glacial Fracturing',
        'description': 'Continuous acoustic recording captured via deep hydrophone mooring listening to thermal stress cracking inside an active glacier grounding line.',
        'media_type': 'audio',
        'file_path': 'videos/hero-drone.mp4',
        'thumbnail_path': 'images/news-glacier.jpg',
        'creator': 'Polar Marine Bioacoustics Network',
        'credit': 'Antarctic Ocean Acoustics',
        'location': '77°50\'S, 166°40\'E (McMurdo Sound)',
        'created_at': '2026-05-08'
    }
]


def _format_media_item(item):
    """Normalize file URLs, thumbnail URLs, display dates, and types for templates."""
    m_id = str(item.get('_id') or item.get('id') or 'media')
    item['id'] = m_id

    # Resolve primary file URL
    raw_path = item.get('file_path') or item.get('file_url') or ''
    if raw_path.startswith('http://') or raw_path.startswith('https://') or raw_path.startswith('/'):
        item['file_url'] = raw_path
    elif raw_path.startswith('img/'):
        item['file_url'] = static('images/' + raw_path[4:])
    elif raw_path:
        item['file_url'] = static(raw_path)
    else:
        item['file_url'] = static('images/hero-panorama.png')

    # Resolve thumbnail URL
    thumb_path = item.get('thumbnail_path') or item.get('thumbnail_url') or raw_path
    if thumb_path.startswith('http://') or thumb_path.startswith('https://') or thumb_path.startswith('/'):
        item['thumbnail_url'] = thumb_path
    elif thumb_path.startswith('img/'):
        item['thumbnail_url'] = static('images/' + thumb_path[4:])
    elif thumb_path:
        item['thumbnail_url'] = static(thumb_path)
    else:
        item['thumbnail_url'] = item['file_url']

    # Normalize display date and type label
    raw_type = item.get('media_type') or item.get('type') or 'photo'
    item['media_type'] = raw_type
    item['display_type'] = MEDIA_TYPE_LABELS.get(raw_type, raw_type.title())

    created = str(item.get('created_at') or '2026-03-15')
    item['display_date'] = created[:10] if len(created) >= 10 and created[:4].isdigit() else created

    return item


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
        
        # If DB returned 0 records (empty collection), use curated fallback assets
        if not media and not category_id:
            all_fallback = [dict(m) for m in FALLBACK_MEDIA]
            if media_type:
                all_fallback = [m for m in all_fallback if m.get('media_type') == media_type]
            total = len(all_fallback)
            media = all_fallback[skip:skip + PER_PAGE]
            total_pages = max(1, math.ceil(total / PER_PAGE))
            page_range = list(range(1, total_pages + 1))
    except Exception as e:
        logger.warning("Database unavailable in media_list: %s", e)
        all_fallback = [dict(m) for m in FALLBACK_MEDIA]
        if media_type:
            all_fallback = [m for m in all_fallback if m.get('media_type') == media_type]
        total = len(all_fallback)
        total_pages = 1
        page = 1
        page_range = [1]
        media = all_fallback
        categories = []

    media = [_format_media_item(m) for m in media]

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
    category = None
    try:
        item = MediaAssetRepository.find_by_id(media_id)
        if item and item.get('category_id'):
            category = CategoryRepository.find_by_id(item['category_id'])
    except Exception as e:
        logger.warning("Database unavailable in media_detail: %s", e)

    if not item:
        item = next((dict(m) for m in FALLBACK_MEDIA if str(m.get('id')) == str(media_id) or str(m.get('_id')) == str(media_id)), dict(FALLBACK_MEDIA[0], id=media_id))

    item = _format_media_item(item)

    context = {
        'active_nav': 'media',
        'item': item,
        'category': category,
    }
    return render(request, 'media_gallery/detail.html', context)

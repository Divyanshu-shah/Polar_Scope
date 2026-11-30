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


from accounts.decorators import login_required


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


@login_required
def about(request):
    """About Polar Scope and its purpose."""
    return render(request, 'core/about.html', {
        'active_nav': 'about',
    })


def contact(request):
    """
    Contact Us view — allows researchers, students, educators, and the public
    to get in touch with the Polar Scope outreach coordination team.
    Handles inquiries for research collaboration, data access, education,
    resource contribution, technical support, and platform feedback.
    Submissions are stored in MongoDB via FeedbackRepository.
    """
    from database.repositories.content import FeedbackRepository

    categories = FeedbackRepository.CATEGORIES
    valid_category_keys = {cat[0] for cat in categories}

    context = {
        'active_nav': 'contact',
        'categories': categories,
        'errors': {},
        'success': False,
        'form_data': {},
    }

    # Pre-fill name and email if user is signed in
    if request.current_user:
        context['form_data']['name'] = request.current_user.get('display_name') or request.current_user.get('username') or ''
        context['form_data']['email'] = request.current_user.get('email', '')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        organization = request.POST.get('organization', '').strip()
        category = request.POST.get('category', 'collaboration').strip().lower()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        form_data = {
            'name': name,
            'email': email,
            'organization': organization,
            'category': category,
            'subject': subject,
            'message': message,
        }
        context['form_data'] = form_data

        # Form Validation
        if not name or len(name) < 2:
            context['errors']['name'] = 'Please enter your full name (at least 2 characters).'

        if not email or '@' not in email or '.' not in email.split('@')[-1]:
            context['errors']['email'] = 'Please provide a valid email address.'

        if category not in valid_category_keys:
            category = 'collaboration'

        if not subject or len(subject) < 3:
            context['errors']['subject'] = 'Please provide a subject line (at least 3 characters).'

        if not message or len(message) < 10:
            context['errors']['message'] = 'Please enter your message (at least 10 characters).'

        if not context['errors']:
            try:
                user_id = request.current_user.get('_id') if request.current_user else None
                FeedbackRepository.create_submission(
                    name=name,
                    email=email,
                    subject=subject,
                    message=message,
                    category=category,
                    organization=organization,
                    user_id=user_id,
                )

                # Send email notification to Admin Gmail in a background thread
                # Uses Resend HTTPS API (port 443) if RESEND_API_KEY is present, with SMTP as fallback.
                # Runs asynchronously so the contact submission responds immediately without latency.
                try:
                    import threading
                    import json
                    import urllib.request
                    import urllib.error
                    from django.core.mail import EmailMessage
                    from django.conf import settings

                    admin_email = getattr(settings, 'ADMIN_EMAIL', 'shahdivyanshu5009@gmail.com')
                    category_label = dict(FeedbackRepository.CATEGORIES).get(category, category.title())

                    email_subject = f"[PolarScope Inquiry] {subject}"
                    dashboard_url = request.build_absolute_uri('/dashboard/feedback/')
                    email_body_plain = (
                        f"You received a new inquiry on the Polar Scope portal:\n\n"
                        f"--------------------------------------------------\n"
                        f"Name:         {name}\n"
                        f"Email:        {email}\n"
                        f"Organization: {organization if organization else 'Not provided'}\n"
                        f"Category:     {category_label}\n"
                        f"Subject:      {subject}\n"
                        f"--------------------------------------------------\n\n"
                        f"Message:\n{message}\n\n"
                        f"--------------------------------------------------\n"
                        f"Manage this submission in Admin Control Center:\n"
                        f"{dashboard_url}\n"
                    )

                    email_body_html = (
                        f"<div style='font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; line-height: 1.6; color: #1e293b; border: 1px solid #e2e8f0; border-radius: 12px; padding: 24px;'>"
                        f"<h2 style='color: #0369a1; margin-top: 0;'>New Inquiry on Polar Scope</h2>"
                        f"<table style='width: 100%; border-collapse: collapse; margin-bottom: 20px; font-size: 14px;'>"
                        f"<tr><td style='padding: 6px 0; font-weight: bold; width: 120px;'>Name:</td><td>{name}</td></tr>"
                        f"<tr><td style='padding: 6px 0; font-weight: bold;'>Email:</td><td><a href='mailto:{email}'>{email}</a></td></tr>"
                        f"<tr><td style='padding: 6px 0; font-weight: bold;'>Organization:</td><td>{organization or 'Not provided'}</td></tr>"
                        f"<tr><td style='padding: 6px 0; font-weight: bold;'>Category:</td><td>{category_label}</td></tr>"
                        f"<tr><td style='padding: 6px 0; font-weight: bold;'>Subject:</td><td>{subject}</td></tr>"
                        f"</table>"
                        f"<div style='background-color: #f8fafc; border-left: 4px solid #0284c7; padding: 16px; border-radius: 4px; margin-bottom: 24px; font-size: 14px; white-space: pre-wrap;'>"
                        f"{message}"
                        f"</div>"
                        f"<a href='{dashboard_url}' style='display: inline-block; background-color: #0284c7; color: #ffffff; text-decoration: none; padding: 10px 20px; border-radius: 8px; font-weight: bold; font-size: 13px;'>View in Control Center</a>"
                        f"</div>"
                    )

                    resend_api_key = getattr(settings, 'RESEND_API_KEY', '').strip()

                    def _dispatch_email():
                        # Method 1: Resend HTTPS API (Port 443 — fully allowed on Render Free Tier)
                        if resend_api_key:
                            try:
                                from_addr = getattr(settings, 'DEFAULT_FROM_EMAIL', 'Polar Scope <onboarding@resend.dev>')
                                # If from_addr does not use a verified domain, default to Resend sandbox sender
                                if '@resend.dev' not in from_addr and not getattr(settings, 'RESEND_CUSTOM_DOMAIN', False):
                                    from_addr = 'Polar Scope <onboarding@resend.dev>'

                                req_payload = {
                                    'from': from_addr,
                                    'to': [admin_email],
                                    'reply_to': email,
                                    'subject': email_subject,
                                    'text': email_body_plain,
                                    'html': email_body_html,
                                }
                                json_payload = json.dumps(req_payload).encode('utf-8')
                                req = urllib.request.Request(
                                    'https://api.resend.com/emails',
                                    data=json_payload,
                                    headers={
                                        'Authorization': f'Bearer {resend_api_key}',
                                        'Content-Type': 'application/json',
                                        'User-Agent': 'PolarScope-Django/1.0',
                                    },
                                    method='POST',
                                )
                                with urllib.request.urlopen(req, timeout=10) as resp:
                                    resp_data = resp.read().decode('utf-8')
                                    logger.info("Resend HTTPS API successfully delivered inquiry email to %s: %s", admin_email, resp_data)
                                    return
                            except urllib.error.HTTPError as http_err:
                                err_detail = http_err.read().decode('utf-8')
                                logger.error("Resend HTTP %s Error: %s", http_err.code, err_detail)
                            except Exception as resend_err:
                                logger.error("Resend API call error: %s", resend_err)

                        # Method 2: Standard SMTP Fallback
                        try:
                            email_msg = EmailMessage(
                                subject=email_subject,
                                body=email_body_plain,
                                from_email=settings.DEFAULT_FROM_EMAIL,
                                to=[admin_email],
                                reply_to=[email],
                            )
                            email_msg.send(fail_silently=False)
                            logger.info("SMTP delivered contact notification to %s for %s", admin_email, email)
                        except Exception as smtp_err:
                            logger.error("SMTP delivery to %s failed: %s (%s)", admin_email, type(smtp_err).__name__, smtp_err)

                    threading.Thread(
                        target=_dispatch_email,
                        daemon=True
                    ).start()
                except Exception as mail_err:
                    logger.warning("Unable to spawn background email dispatcher: %s", mail_err)

                context['success'] = True
                context['form_data'] = {}  # Clear form on successful submission
            except Exception as e:
                logger.error("Error saving contact submission: %s", e)
                context['errors']['general'] = 'An unexpected error occurred while sending your message. Please try again.'

    return render(request, 'core/contact.html', context)


def custom_404(request, exception=None):
    """Render custom 404 error page."""
    return render(request, 'errors/404.html', status=404)


def custom_500(request):
    """Render custom 500 error page."""
    return render(request, 'errors/500.html', status=500)

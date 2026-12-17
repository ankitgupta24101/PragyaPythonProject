from datetime import datetime, timezone
from pathlib import Path

from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from django.urls.resolvers import RoutePattern

from . import urls
from .models import BlogPost


class StaticViewSitemap(Sitemap):
    protocol = "https"

    def items(self):
        ignored_names = {
            # Authentication
            "login",
            "logout",
            "register",
            "forgot_password",
            "reset_password",

            # Admin
            "admin:index",

            # Backend/AJAX endpoints
            "process_text",
            "summarize_text",
            "save_execution",
            "erp_analytics_api",
            
            # Special files
            "robots",
        }
        
        ignored_paths = {
            "/ads.txt",
            "/ai-tutor/save-code/",
            "/ai-tutor/load-code/",
        }

        pages = []

        for pattern in urls.urlpatterns:

            # Skip unnamed URLs
            if getattr(pattern, "name", None) is None:
                continue

            # Skip ignored URLs
            if pattern.name in ignored_names:
                continue

            # Skip URLs requiring parameters
            if isinstance(pattern.pattern, RoutePattern):
                if "<" in pattern.pattern._route:
                    continue
            
            if reverse(pattern.name) in ignored_paths:
                continue

            pages.append(pattern.name)

        # Remove duplicates while preserving order
        return list(dict.fromkeys(pages))

    def location(self, item):
        return reverse(item)


class BlogSitemap(Sitemap):
    protocol = "https"

    def items(self):
        return (
            BlogPost.objects
            .filter(slug__isnull=False)
            .exclude(slug="")
            .order_by("-published_at")
        )

    def location(self, obj):
        return reverse(
            "blog_detail",
            kwargs={"slug": obj.slug},
        )

    def lastmod(self, obj):
        return obj.published_at

class StudyNotesSitemap(Sitemap):
    protocol = "https"

    # Change BASE_DIR if your view reads study-notes from MEDIA_ROOT or another folder
    notes_root = Path(settings.BASE_DIR) / "study-notes"
    excluded_dirs = {".ipynb_checkpoints", "__pycache__", ".git"}

    def items(self):
        if not self.notes_root.exists():
            return []

        entries = []
        for path in sorted(self.notes_root.rglob("*")):
            rel = path.relative_to(self.notes_root)
            if any(part.startswith(".") or part in self.excluded_dirs for part in rel.parts):
                continue
            entries.append(path)

        return entries

    def location(self, path):
        rel_path = path.relative_to(self.notes_root).as_posix()
        return reverse("study_notes", kwargs={"path": rel_path})

    def lastmod(self, path):
        return datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc)
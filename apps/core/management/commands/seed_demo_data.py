"""
Populates the database with realistic (non-lorem-ipsum) interior-design
placeholder content so the site is demoable immediately after setup, per
spec §36. Placeholder images are generated locally with Pillow (soft
gradient tiles with a caption) since no external image host is reachable
from this environment — swap them for real photography before going live.

Usage: python manage.py seed_demo_data
"""
import io
import random

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify
from PIL import Image, ImageDraw, ImageFont

from apps.accounts.models import Role, User
from apps.blog.models import BlogCategory, BlogPost
from apps.core.models import SectionToggle, SiteSettings
from apps.media_manager.models import GalleryImage, MediaCategory
from apps.projects.models import Project, ProjectCategory, ProjectImage
from apps.services.models import Service
from apps.testimonials.models import Testimonial

PALETTE = ["#6C3CE9", "#8B5CF6", "#B794F6", "#4C1D95", "#D6BCFA", "#7C3AED"]


def make_placeholder_image(label: str, size=(1200, 800)) -> ContentFile:
    """Generates a soft gradient tile with a centered caption — good enough
    to demo layouts without pretending to be real photography."""
    color = random.choice(PALETTE)
    img = Image.new("RGB", size, color)
    draw = ImageDraw.Draw(img)
    # subtle diagonal shading
    for i in range(0, size[0], 40):
        draw.line([(i, 0), (0, i)], fill="#00000010", width=6)
    try:
        font = ImageFont.load_default(size=36)
    except TypeError:
        font = ImageFont.load_default()
    text = label[:40]
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size[0] - tw) / 2, (size[1] - th) / 2), text, fill="white", font=font)
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=85)
    return ContentFile(buffer.getvalue(), name=f"{slugify(label)}.jpg")


class Command(BaseCommand):
    help = "Seed realistic interior-design placeholder content."

    def handle(self, *args, **options):
        self.stdout.write("Seeding site settings & homepage sections...")
        settings_obj = SiteSettings.objects.current()
        settings_obj.about_description = (
            "Studio Verve Interiors designs homes and workplaces that balance "
            "everyday practicality with a distinct sense of style. Founded by a "
            "small team of architects and designers, we've grown into a "
            "full-service studio trusted for residential and commercial fit-outs "
            "across the city."
        )
        settings_obj.mission = "To design spaces that genuinely improve how people live and work in them."
        settings_obj.vision = "To be the most trusted interior design studio for families and businesses building their first great space."
        settings_obj.values = "Craftsmanship\nHonest budgeting\nOn-time delivery\nSustainable materials"
        settings_obj.history = (
            "We started in 2013 with a single 2BHK renovation project and a promise to "
            "never miss a handover date. Over a decade later, that promise is still the "
            "core of how we run every project — residential or commercial."
        )
        settings_obj.default_seo_title = "Studio Verve Interiors — Premium Interior Design Studio"
        settings_obj.default_seo_description = "Residential and commercial interior design, modular kitchens, and full-home renovations."
        settings_obj.footer_text = "Designing spaces that feel like you, since 2013."
        settings_obj.save()

        for key, limit in [
            ("hero", 1), ("services", 6), ("projects", 6), ("gallery", 8),
            ("videos", 3), ("blog", 4), ("testimonials", 5), ("about", 1), ("contact", 1),
        ]:
            SectionToggle.objects.update_or_create(
                section_key=key, defaults={"is_enabled": key != "videos", "display_limit": limit}
            )

        self.stdout.write("Seeding services...")
        services_data = [
            ("Residential Interior Design", "Full-home interior design from concept to handover, tailored to how your family actually lives.", 150000),
            ("Modular Kitchen", "Space-efficient modular kitchens with premium hardware and finishes built to last.", 220000),
            ("Living Room Design", "Statement living rooms designed around light, flow, and the furniture you already love.", 90000),
            ("Bedroom Design", "Calm, functional bedroom interiors with smart storage and considered lighting.", 75000),
            ("Office Interiors", "Workspace design that balances focus areas, collaboration zones, and brand identity.", 300000),
            ("Renovation", "End-to-end renovation of existing homes — structural, electrical, and finishing work included.", 250000),
        ]
        services = []
        for i, (name, desc, price) in enumerate(services_data):
            service, _ = Service.objects.update_or_create(
                slug=slugify(name),
                defaults=dict(
                    name=name, description=desc, starting_price=price,
                    status=Service.STATUS_PUBLISHED, display_order=i, is_featured=i < 3,
                ),
            )
            if not service.image:
                service.image.save(f"{service.slug}.jpg", make_placeholder_image(name), save=True)
            services.append(service)

        self.stdout.write("Seeding project categories & projects...")
        category_names = ["Residential", "Commercial", "Office", "Kitchen", "Bedroom", "Living Room"]
        categories = {}
        for name in category_names:
            cat, _ = ProjectCategory.objects.update_or_create(slug=slugify(name), defaults={"name": name})
            categories[name] = cat

        projects_data = [
            ("Modern Minimalist Villa", "Residential", "Whitefield, Bengaluru", "A 4BHK villa reimagined with warm minimalism — natural wood, muted tones, and generous negative space."),
            ("Contemporary Kitchen", "Kitchen", "Adyar, Chennai", "A U-shaped modular kitchen with quartz countertops and integrated appliances for a family of five."),
            ("Luxury Bedroom Suite", "Bedroom", "Bandra, Mumbai", "A master suite with a walk-in wardrobe, backlit headboard, and a reading nook by the window."),
            ("Premium Office Interior", "Office", "Hitech City, Hyderabad", "A 40-seat office fit-out balancing open collaboration space with acoustically treated focus rooms."),
            ("Modern Living Room", "Living Room", "Salt Lake, Kolkata", "An open-plan living and dining area anchored by a fluted TV console and a custom sectional sofa."),
            ("Boutique Retail Office", "Commercial", "Koregaon Park, Pune", "A retail-meets-office space for a design-led fashion brand, with a flexible showroom floor."),
        ]
        projects = []
        for i, (title, cat_name, location, desc) in enumerate(projects_data):
            project, _ = Project.objects.update_or_create(
                slug=slugify(title),
                defaults=dict(
                    title=title, description=desc, location=location, category=categories[cat_name],
                    completion_date=timezone.now().date(), status=Project.STATUS_PUBLISHED,
                    display_order=i, is_featured=i < 4,
                ),
            )
            if not project.cover_image:
                project.cover_image.save(f"{project.slug}-cover.jpg", make_placeholder_image(title), save=True)
            if not project.images.exists():
                for j in range(3):
                    img = ProjectImage(project=project, display_order=j)
                    img.image.save(f"{project.slug}-{j}.jpg", make_placeholder_image(f"{title} {j+1}"), save=True)
            projects.append(project)

        self.stdout.write("Seeding gallery images...")
        gallery_cat, _ = MediaCategory.objects.update_or_create(slug="interiors", defaults={"name": "Interiors"})
        gallery_labels = [
            "Sunlit Reading Corner", "Marble Kitchen Island", "Statement Staircase",
            "Balcony Lounge", "Walk-in Wardrobe", "Home Office Nook",
            "Dining Room Detail", "Spa-style Bathroom",
        ]
        for i, label in enumerate(gallery_labels):
            image, created = GalleryImage.objects.update_or_create(
                title=label,
                defaults=dict(
                    category=gallery_cat, status=GalleryImage.STATUS_PUBLISHED,
                    display_order=i, is_featured=i < 4, alt_text=label,
                ),
            )
            if not image.image:
                image.image.save(f"{slugify(label)}.jpg", make_placeholder_image(label), save=True)

        self.stdout.write("Seeding blog...")
        admin_user = User.objects.filter(role=Role.SUPER_ADMIN).first() or User.objects.filter(is_superuser=True).first()
        blog_cat, _ = BlogCategory.objects.update_or_create(slug="design-tips", defaults={"name": "Design Tips"})
        blog_data = [
            ("5 Small Kitchen Layouts That Actually Work", "A look at layouts that make the most of compact kitchens without feeling cramped."),
            ("How to Choose a Sofa That Survives Real Life", "Fabric, frame, and fill — what actually matters when buying a sofa for daily use."),
            ("Lighting Layers: Ambient, Task, and Accent Explained", "Why one ceiling light is never enough, and how to layer lighting properly."),
            ("Budgeting for a Full Home Renovation", "A realistic breakdown of where renovation budgets typically go, room by room."),
        ]
        for i, (title, desc) in enumerate(blog_data):
            post, _ = BlogPost.objects.update_or_create(
                slug=slugify(title),
                defaults=dict(
                    title=title, content=f"<p>{desc}</p><p>This is placeholder content — replace with the real article before publishing.</p>",
                    author=admin_user, category=blog_cat, status=BlogPost.STATUS_PUBLISHED,
                    published_at=timezone.now(), is_featured=i < 2,
                    seo_title=title, seo_description=desc, display_order=i,
                ),
            )
            if not post.featured_image:
                post.featured_image.save(f"{post.slug}.jpg", make_placeholder_image(title), save=True)

        self.stdout.write("Seeding testimonials...")
        testimonials_data = [
            ("Ananya Rao", 5, "The team delivered exactly what we pictured — and stayed within budget the whole way through."),
            ("Vikram Sen", 5, "Professional from day one. Our office fit-out was finished two days early."),
            ("Priya Menon", 4, "Loved the kitchen design. A few finishing touches took longer than expected, but worth the wait."),
        ]
        for i, (name, rating, comment) in enumerate(testimonials_data):
            Testimonial.objects.update_or_create(
                name=name, comment=comment,
                defaults=dict(rating=rating, status=Testimonial.STATUS_APPROVED, is_featured=i < 2, display_order=i),
            )

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))

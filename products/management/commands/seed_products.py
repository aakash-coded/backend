from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from products.models import Category, Product


CATEGORIES = {
    "Notebooks": "Premium notebooks, journals, and writing books.",
    "Pens & Pencils": "Pens, pencils, markers, and everyday writing tools.",
    "Paper & Notes": "Paper packs, sticky notes, memo pads, and study cards.",
    "Books & Study": "Study books, planners, covers, and reading accessories.",
    "Office Supplies": "Desk and document essentials for home or office.",
    "Art & Craft": "Sketching, painting, geometry, and craft materials.",
}

PRODUCTS = [
    ("Classic Leather Journal", "Notebooks", "399.00", "Soft leather-look journal with ruled pages for daily writing."),
    ("Spiral Bound A4 Notebook", "Notebooks", "149.00", "Durable A4 spiral notebook for school, college, and office notes."),
    ("Hardcover Ruled Notebook", "Notebooks", "249.00", "Sturdy hardcover notebook with smooth writing paper."),
    ("Pocket Memo Notebook", "Notebooks", "89.00", "Compact memo notebook for quick notes on the move."),
    ("Dotted Bullet Journal", "Notebooks", "299.00", "Dot-grid journal for planning, habit tracking, and sketches."),
    ("Subject Divider Notebook", "Notebooks", "219.00", "Multi-section notebook for organized class notes."),
    ("Premium Kraft Notebook", "Notebooks", "179.00", "Eco kraft-cover notebook with clean ruled pages."),
    ("Executive Meeting Notebook", "Notebooks", "349.00", "Professional notebook for meetings and work notes."),
    ("Campus Long Notebook", "Notebooks", "129.00", "Long-size notebook for everyday classwork."),
    ("Gel Pen Set 10 Pack", "Pens & Pencils", "199.00", "Smooth gel pens in assorted ink colors."),
    ("Ballpoint Pen Blue Pack", "Pens & Pencils", "99.00", "Reliable blue ball pens for daily writing."),
    ("Premium Fountain Pen", "Pens & Pencils", "699.00", "Elegant fountain pen with a smooth nib."),
    ("Mechanical Pencil Set", "Pens & Pencils", "169.00", "Mechanical pencils with refill leads and erasers."),
    ("Graphite Pencil Pack", "Pens & Pencils", "79.00", "Classic HB pencils for school and sketching."),
    ("Colored Pencil Tin", "Pens & Pencils", "249.00", "Bright colored pencils packed in a reusable tin."),
    ("Highlighter Set", "Pens & Pencils", "189.00", "Pastel highlighters for notes and study pages."),
    ("Permanent Marker Trio", "Pens & Pencils", "149.00", "Black permanent markers for labeling and projects."),
    ("Whiteboard Marker Set", "Pens & Pencils", "229.00", "Low-odor whiteboard markers in four colors."),
    ("Sticky Notes Bundle", "Paper & Notes", "119.00", "Colorful sticky notes for reminders and page flags."),
    ("A4 Copier Paper Ream", "Paper & Notes", "329.00", "Bright white copier paper for printing and writing."),
    ("Index Cards Pack", "Paper & Notes", "99.00", "Ruled cards for study prompts and quick references."),
    ("Pastel Memo Pad", "Paper & Notes", "89.00", "Tear-off memo pad for task lists and reminders."),
    ("Graph Paper Pad", "Paper & Notes", "139.00", "Grid paper pad for math, diagrams, and planning."),
    ("Loose Leaf Sheets", "Paper & Notes", "159.00", "Punched ruled sheets for binders and files."),
    ("Revision Flash Cards", "Paper & Notes", "129.00", "Compact flash cards for exam preparation."),
    ("Color Origami Paper", "Paper & Notes", "149.00", "Assorted square sheets for crafts and projects."),
    ("Dictionary Compact Edition", "Books & Study", "299.00", "Handy reference dictionary for students."),
    ("Exam Planner Book", "Books & Study", "249.00", "Study planner with calendars, goals, and trackers."),
    ("Reading Log Book", "Books & Study", "199.00", "Track books, notes, ratings, and reading goals."),
    ("Workbook Practice Set", "Books & Study", "349.00", "Practice workbook for exercises and revision."),
    ("Subject Guide Book", "Books & Study", "399.00", "Study guide with summaries and quick revision pages."),
    ("Book Cover Roll", "Books & Study", "129.00", "Transparent cover roll to protect textbooks."),
    ("Bookmark Set", "Books & Study", "79.00", "Durable bookmarks for readers and students."),
    ("Textbook Label Stickers", "Books & Study", "69.00", "Writable labels for books, notebooks, and study files."),
    ("Desk Organizer", "Office Supplies", "349.00", "Multi-compartment organizer for pens, notes, and clips."),
    ("Stapler With Pins", "Office Supplies", "179.00", "Compact stapler supplied with staple pins."),
    ("Paper Clips Box", "Office Supplies", "69.00", "Rust-resistant clips for documents and reports."),
    ("Binder Clips Assorted", "Office Supplies", "119.00", "Assorted binder clips for papers and files."),
    ("Transparent Tape Roll", "Office Supplies", "49.00", "Clear tape for packing, crafts, and office use."),
    ("Glue Stick Pack", "Office Supplies", "99.00", "Easy-glide glue sticks for paper and craft work."),
    ("Document File Folder", "Office Supplies", "149.00", "Plastic file folder for certificates and paperwork."),
    ("Desk Scissors", "Office Supplies", "129.00", "Sharp stainless-steel scissors for office use."),
    ("Sketchbook A4", "Art & Craft", "249.00", "Heavy paper sketchbook for pencil and ink work."),
    ("Watercolor Brush Set", "Art & Craft", "299.00", "Assorted brushes for watercolor and poster colors."),
    ("Poster Color Set", "Art & Craft", "229.00", "Vivid poster colors for school and craft projects."),
    ("Craft Paper Pack", "Art & Craft", "179.00", "Color craft sheets for cards and decorations."),
    ("Washi Tape Set", "Art & Craft", "199.00", "Patterned tapes for journaling and gift wrapping."),
    ("Oil Pastel Box", "Art & Craft", "249.00", "Smooth oil pastels in rich colors."),
    ("Drawing Compass Kit", "Art & Craft", "159.00", "Geometry kit with compass, divider, and lead."),
    ("Acrylic Paint Tubes", "Art & Craft", "349.00", "Acrylic color tubes for canvas and craft surfaces."),
]


class Command(BaseCommand):
    help = "Seed the stationery product catalog."

    def handle(self, *args, **options):
        category_map = {}
        for name, description in CATEGORIES.items():
            category, _ = Category.objects.update_or_create(
                name=name,
                defaults={
                    "slug": slugify(name),
                    "description": description,
                },
            )
            category_map[name] = category

        for index, (title, category_name, price, description) in enumerate(PRODUCTS, start=1):
            Product.objects.update_or_create(
                slug=slugify(title),
                defaults={
                    "title": title,
                    "category": category_map[category_name],
                    "price": Decimal(price),
                    "stock_quantity": 100 + index,
                    "brand": "Sri Thanam Papers",
                    "is_featured": index <= 8,
                    "description": description,
                    "sku": f"STP-{index:03d}",
                },
            )

        self.stdout.write(self.style.SUCCESS(f"Seeded {len(PRODUCTS)} stationery products."))

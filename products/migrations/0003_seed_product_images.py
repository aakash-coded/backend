from django.db import migrations


PRODUCT_IMAGES = {
    "Classic Leather Journal": "products/classic_leather_journal.png.jpg",
    "Spiral Bound A4 Notebook": "products/spiral_bound_a4_notebook.png.png",
    "Hardcover Ruled Notebook": "products/hardcover_ruled_notebook.png.jpg",
    "Pocket Memo Notebook": "products/pocket_memo_notebook.png.jpg",
    "Dotted Bullet Journal": "products/dotted_bullet_journal.png.jpg",
    "Subject Divider Notebook": "products/subject_divider_notebook.png.jpg",
    "Premium Kraft Notebook": "products/premium_kraft_notebook.png.jpg",
    "Executive Meeting Notebook": "products/executive_meeting_notebook.png.jpg",
    "Campus Long Notebook": "products/campus_long_notebook.png.jpg",
    "Gel Pen Set 10 Pack": "products/gel_pen_set_10_pack.png.png",
    "Ballpoint Pen Blue Pack": "products/ballpoint_pen_blue_pack.png.jpg",
    "Premium Fountain Pen": "products/premium_fountain_pen.png.jpg",
    "Mechanical Pencil Set": "products/mechanical_pencil_set.png.jpg",
    "Graphite Pencil Pack": "products/graphite_pencil_pack.png.jpg",
    "Colored Pencil Tin": "products/colored_pencil_tin.png.jpg",
    "Highlighter Set": "products/highlighter_set.png.jpg",
    "Permanent Marker Trio": "products/permanent_marker_trio.png.jpg",
    "Whiteboard Marker Set": "products/whiteboard_marker_set.png.jpg",
    "Sticky Notes Bundle": "products/sticky_notes_bundle.png.jpg",
    "A4 Copier Paper Ream": "products/a4_copier_paper_ream.png.jpg",
    "Index Cards Pack": "products/index_cards_pack.png.jpg",
    "Pastel Memo Pad": "products/pastel_memo_pad.png.png",
    "Graph Paper Pad": "products/graph_paper_pad.png.png",
    "Loose Leaf Sheets": "products/loose_leaf_sheets.png.png",
    "Revision Flash Cards": "products/revision_flash_cards.png.png",
    "Color Origami Paper": "products/color_origami_paper.png.png",
    "Dictionary Compact Edition": "products/dictionary_compact_edition.png.png",
    "Exam Planner Book": "products/exam_planner_book.png.png",
    "Reading Log Book": "products/reading_log_book.png.png",
    "Workbook Practice Set": "products/workbook_practice_set.png.png",
    "Subject Guide Book": "products/subject_guide_book.png.png",
    "Book Cover Roll": "products/book_cover_roll.png.png",
    "Bookmark Set": "products/bookmark_set.png.png",
    "Textbook Label Stickers": "products/textbook_label_stickers.png.png",
    "Desk Organizer": "products/desk_organizer.png.png",
    "Stapler With Pins": "products/stapler_with_pins.png.png",
    "Paper Clips Box": "products/paper_clips_box.png.png",
    "Binder Clips Assorted": "products/binder_clips_assorted.png.png",
    "Transparent Tape Roll": "products/transparent_tape_roll.png.png",
    "Glue Stick Pack": "products/glue_stick_pack.png.png",
    "Document File Folder": "products/document_file_folder.png.png",
    "Desk Scissors": "products/desk_scissors.png.png",
    "Sketchbook A4": "products/sketchbook_a4.png.png",
    "Watercolor Brush Set": "products/watercolor_brush_set.png.png",
    "Poster Color Set": "products/poster_color_set.png.png",
    "Craft Paper Pack": "products/craft_paper_pack.png.png",
    "Washi Tape Set": "products/washi_tape_set.png.png",
    "Oil Pastel Box": "products/oil_pastel_box.png.png",
    "Drawing Compass Kit": "products/drawing_compass_kit.png.png",
    "Acrylic Paint Tubes": "products/acrylic_paint_tubes.png.png",
}


def seed_product_images(apps, schema_editor):
    Product = apps.get_model("products", "Product")

    for title, image in PRODUCT_IMAGES.items():
        Product.objects.filter(title=title).update(image=image)


class Migration(migrations.Migration):
    dependencies = [
        ("products", "0002_seed_stationery_products"),
    ]

    operations = [
        migrations.RunPython(seed_product_images, migrations.RunPython.noop),
    ]

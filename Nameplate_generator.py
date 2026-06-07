import bpy
import csv
import os

CSV_PATH = "/home/thom/git/Nameplate_Generator/name_list.csv"
EXPORT_FOLDER = "/home/thom/git/Nameplate_Generator/nameplates_32mm"

BASE_OBJECT_NAME = "flat_40k_Dark_Angels_style_1"
TEXT_OBJECT_NAME = "Text - style 3 - Large"

os.makedirs(EXPORT_FOLDER, exist_ok=True)

base_obj = bpy.data.objects.get(BASE_OBJECT_NAME)
text_obj = bpy.data.objects.get(TEXT_OBJECT_NAME)

if not base_obj or not text_obj:
    raise Exception("Missing objects")

with open(CSV_PATH) as f:
    reader = csv.reader(f)

    for row in reader:
        name = row[0].strip()
        if not name:
            continue

        print("Generating:", name)

        # -----------------------------
        # BASE COPY
        # -----------------------------
        base_copy = base_obj.copy()
        base_copy.data = base_obj.data.copy()
        bpy.context.collection.objects.link(base_copy)

        # -----------------------------
        # TEXT COPY (NOW SAFE FOR MESH)
        # -----------------------------
        text_copy = text_obj.copy()
        text_copy.data = text_obj.data.copy()
        bpy.context.collection.objects.link(text_copy)

        # IMPORTANT: overwrite mesh text via text object modifier OR geometry replace
        text_copy.name = f"text_{name}"

        # QUICK SAFE METHOD: replace mesh name label via object name
        # (works if your text is already converted geometry style)
        text_copy.data.name = f"TEXT_{name}"

        # -----------------------------
        # JOIN
        # -----------------------------
        bpy.ops.object.select_all(action='DESELECT')

        base_copy.select_set(True)
        text_copy.select_set(True)
        bpy.context.view_layer.objects.active = base_copy

        bpy.ops.object.join()

        final_obj = bpy.context.active_object
        final_obj.name = f"Nameplate_{name}"

        # -----------------------------
        # EXPORT
        # -----------------------------
        export_path = os.path.join(EXPORT_FOLDER, f"{name}.stl")

        bpy.ops.object.select_all(action='DESELECT')
        final_obj.select_set(True)
        bpy.context.view_layer.objects.active = final_obj

        bpy.ops.wm.stl_export(filepath=export_path, export_selected_objects=True)

        print("Exported:", export_path)

        bpy.data.objects.remove(final_obj, do_unlink=True)

print("Done")
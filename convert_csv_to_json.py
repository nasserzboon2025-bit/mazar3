#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
سكربت تحويل ملف Excel/CSV إلى farms.json
المستخدم: يعدل ملف Excel ويشغل هذا السكربت → يولد farms.json جاهز
"""

import csv
import json
import os
import sys

# ============================================
# الإعدادات - عدل هنا حسب احتياجك
# ============================================
CSV_FILE = "farms.csv"        # اسم ملف Excel/CSV
JSON_FILE = "farms.json"      # اسم الملف الناتج
IMAGES_FOLDER = "images"      # مجلد الصور الرئيسي

# ============================================
# دوال مساعدة
# ============================================

def clean_value(value):
    """تنظيف القيمة من فراغات"""
    if value is None:
        return ""
    return str(value).strip()

def parse_bool(value):
    """تحويل نعم/لا إلى true/false"""
    value = clean_value(value).lower()
    return value in ['true', 'yes', 'نعم', '1', 'true']

def parse_int(value, default=0):
    """تحويل إلى رقم"""
    try:
        return int(float(clean_value(value)))
    except:
        return default

def parse_list(value, max_items=20):
    """تحويل نص مفصول بفواصل إلى قائمة"""
    if not value:
        return []
    items = [item.strip() for item in str(value).split(",") if item.strip()]
    return items[:max_items]

def generate_gallery(farm_id, num_images=20):
    """توليد مسارات صور الألبوم تلقائياً"""
    return [f"{IMAGES_FOLDER}/farm{farm_id}/{i}.jpg" for i in range(1, num_images + 1)]

def csv_to_json():
    """الدالة الرئيسية للتحويل"""

    # التحقق من وجود الملف
    if not os.path.exists(CSV_FILE):
        print(f"❌ خطأ: لم يتم العثور على ملف '{CSV_FILE}'")
        print("💡 تأكد أن ملف Excel محفوظ بصيغة CSV في نفس المجلد")
        sys.exit(1)

    farms = []

    with open(CSV_FILE, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)

        for row in reader:
            farm_id = parse_int(row.get('id', 0))
            if farm_id == 0:
                continue

            # توليد مسارات الصور
            main_image = clean_value(row.get('main_image', ''))
            if not main_image:
                main_image = f"{IMAGES_FOLDER}/farm{farm_id}/main.jpg"

            # توليد الألبوم (20 صورة)
            gallery_input = clean_value(row.get('gallery', ''))
            if gallery_input:
                gallery = parse_list(gallery_input, 20)
            else:
                gallery = generate_gallery(farm_id, 20)

            # توليد الميزات
            features_input = clean_value(row.get('features', ''))
            if features_input:
                features = parse_list(features_input, 15)
            else:
                features = [
                    clean_value(row.get(f'feature{i}', '')) 
                    for i in range(1, 11)
                    if clean_value(row.get(f'feature{i}', ''))
                ]

            farm = {
                "id": farm_id,
                "name": clean_value(row.get('name', f'مزرعة {farm_id}')),
                "location": clean_value(row.get('location', '')),
                "region": clean_value(row.get('region', '')),

                # الأسعار
                "price_day": parse_int(row.get('price_day', 0)),
                "price_night": parse_int(row.get('price_night', 0)),
                "price_fri_day": parse_int(row.get('price_fri_day', 0)),
                "price_fri_night": parse_int(row.get('price_fri_night', 0)),
                "price_sat_day": parse_int(row.get('price_sat_day', 0)),
                "price_sat_night": parse_int(row.get('price_sat_night', 0)),

                # الصور
                "main_image": main_image,
                "gallery": gallery,

                # الميزات
                "features": features,

                # التواصل
                "whatsapp": clean_value(row.get('whatsapp', '')),
                "description": clean_value(row.get('description', '')),
                "capacity": clean_value(row.get('capacity', '')),

                # الخصائص المنطقية
                "has_pool": parse_bool(row.get('has_pool', 'false')),
                "has_wifi": parse_bool(row.get('has_wifi', 'false')),
                "has_children_games": parse_bool(row.get('has_children_games', 'false')),
                "has_barbecue": parse_bool(row.get('has_barbecue', 'false'))
            }

            farms.append(farm)
            print(f"✅ تمت إضافة: {farm['name']} (ID: {farm_id})")

    # حفظ JSON
    output = {"farms": farms}

    with open(JSON_FILE, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n🎉 تم بنجاح! تم إنشاء '{JSON_FILE}' بـ {len(farms)} مزرعة")
    print(f"📁 الملف موجود في: {os.path.abspath(JSON_FILE)}")

# ============================================
# تشغيل
# ============================================
if __name__ == "__main__":
    print("=" * 50)
    print("🚀 محول Excel → JSON لمزارع للإيجار اليومي")
    print("=" * 50)
    csv_to_json()

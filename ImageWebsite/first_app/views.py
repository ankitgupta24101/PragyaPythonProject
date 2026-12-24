import os
import json
import numpy as np
from PIL import Image
from io import BytesIO
from django.core.files.base import ContentFile
from django.db import transaction
from django.http import HttpResponse, JsonResponse, StreamingHttpResponse, FileResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.template import loader
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.middleware.csrf import get_token
from django.views.static import serve
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from tensorflow.keras.preprocessing import image
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.gis.geoip2 import GeoIP2
from .models import UserAccount, ContactMessage, Feedback, BlogPost, BlogCategory, CodeExecution,Service,HomePage,AITutorPage, AITool, Subject, Teacher, DayOfWeek, ClassGroup, PeriodTime, TimetableEntry, Technology, SocialSharePlatform,CodeExecution_C,UserSavedCCode,PrivacyPolicy
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch
import importlib.util
import time
import nbformat
from nbconvert import HTMLExporter
from django.core.cache import cache
from django.views.decorators.cache import never_cache
import urllib.request
import urllib.parse

# Load your trained model once
import tensorflow as tf
from decimal import Decimal
from django.db.models import Sum
from django.utils import timezone
from .models import (
    ERPCompanySettings,
    ERPVendor,
    ERPInventoryItem,
    ERPPurchaseOrder,
    ERPProductionOrder,
    ERPQualityInspection,
    ERPMachine,
    ERPSalesOrder,
    ERPFinancialRecord,
    ERPEmployee,
    ERPAttendance,
    ERPAlert,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# MODEL_PATH = os.path.join(BASE_DIR, "../ImageWebsite/AIModel/Model/my_model.keras")
# ANIMAL_MODEL_PATH = os.path.join(BASE_DIR, "../ImageWebsite/AIModel/Model/artifacts/animal_model_final.keras")
# ANIMAL_CLASS_NAMES_PATH = os.path.join(BASE_DIR, "../ImageWebsite/AIModel/Model/artifacts/animal_class_names.json")
ANIMAL_MODEL_PATH = os.path.join(BASE_DIR, "AIModel", "Model", "artifacts", "animal_model_final.keras")
ANIMAL_CLASS_NAMES_PATH = os.path.join(BASE_DIR, "AIModel", "Model", "artifacts", "animal_class_names.json")
AI_NOTES_FILE_PATH = os.path.join(BASE_DIR, "AIModel", "Model", "artifacts","notes","Notes_model.py")

spec = importlib.util.spec_from_file_location("Notes_model", AI_NOTES_FILE_PATH)
AI_Notes_model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AI_Notes_model)
saved_model = tf.keras.models.load_model(ANIMAL_MODEL_PATH)
saved_animal_model = tf.keras.models.load_model(ANIMAL_MODEL_PATH)
with open(ANIMAL_CLASS_NAMES_PATH, "r") as f:
    class_names = json.load(f)

# External AIModel folder

# Map folder names to their actual paths
# STATIC_FOLDERS = {
#     'CSS': os.path.join(BASE_DIR, '../ImageWebsite/HtmlWebsite/CSS/'),
#     'Image': os.path.join(BASE_DIR, '../ImageWebsite/HtmlWebsite/Image/'),
#     'JavaScript': os.path.join(BASE_DIR, '../ImageWebsite/HtmlWebsite/JavaScript/'),
#     'AIModel': os.path.join(BASE_DIR, '../ImageWebsite/AIModel/Model/'),
#     'Artifacts': os.path.join(BASE_DIR, '../ImageWebsite/AIModel/Model/artifacts/'),
# }
# CHANGE THIS ENTIRE DICT TO:

STATIC_FOLDERS = {
    'CSS': os.path.join(BASE_DIR, 'HtmlWebsite', 'CSS'),
    'Image': os.path.join(BASE_DIR, 'HtmlWebsite', 'Image'),
    'JavaScript': os.path.join(BASE_DIR, 'HtmlWebsite', 'JavaScript'),
    'AIModel': os.path.join(BASE_DIR, 'AIModel', 'Model'),
    'Artifacts': os.path.join(BASE_DIR, 'AIModel', 'Model', 'artifacts'),
    'Interview': os.path.join(BASE_DIR, 'Interview'),
}

def get_footer_data():
    # Attempt to fetch the list of platforms from the cache
    validated_footer = cache.get('footer_data')
    
    if not validated_footer:
        # If the cache is empty, fetch all active platforms from the database
        # They will automatically be sorted by the 'order' field you set in the model
        platforms = SocialSharePlatform.objects.all()
        
        # Convert the queryset to a list so it can be easily iterated over in the template
        validated_footer = list(platforms)
        
        # Save the list to the cache for 24 hours (86400 seconds)
        cache.set('footer_data', validated_footer, 86400)

    return validated_footer

def global_footer(request):
    # This automatically passes your cached footer list to every page
    return {'footer': get_footer_data()}
    
@never_cache
def home_page(request):
    validated_home = cache.get('home_page_data')
    all_services = cache.get('services_data')
    validated_technologies = cache.get('tech_data')
    if not validated_home or not all_services or not validated_technologies:
        all_services = list(Service.objects.all())
        all_technologies = list(Technology.objects.all())
        home_record = HomePage.objects.first()
        # 1. Initialize a perfectly safe dictionary. 
        # This guarantees the template never crashes, even if the database is completely empty.
        validated_home = {
            'title': '',
            'subtitle': '',
            'primary_btn_text': '',
            'primary_btn_link': '',
            'secondary_btn_text': '',
            'secondary_btn_link': '',
            'study_notes_btn_text': '',
            'study_notes_btn_link':'',
            'hero_image': None,
            'image_alt_text': '',
            'services_label': '',
            'services_heading_main': '',
            'services_heading_highlight': ''
        }
        # 2. Perform Backend Validation
        if home_record:
            if home_record.title:
                validated_home['title'] = home_record.title
            
            if home_record.subtitle:
                validated_home['subtitle'] = home_record.subtitle
            
            # VALIDATION: Only pass the primary button if BOTH text and link are filled out
            if home_record.primary_btn_text and home_record.primary_btn_link:
                validated_home['primary_btn_text'] = home_record.primary_btn_text
                validated_home['primary_btn_link'] = home_record.primary_btn_link
            
            # VALIDATION: Only pass the secondary button if BOTH text and link are filled out
            if home_record.secondary_btn_text and home_record.secondary_btn_link:
                validated_home['secondary_btn_text'] = home_record.secondary_btn_text
                validated_home['secondary_btn_link'] = home_record.secondary_btn_link
            
            # VALIDATION: Only pass the study notes button if BOTH text and link are filled out
            if home_record.study_notes_btn_text and home_record.study_notes_btn_link:
                validated_home['study_notes_btn_text'] = home_record.study_notes_btn_text
                validated_home['study_notes_btn_link'] = home_record.study_notes_btn_link

            # VALIDATION: Ensure the image actually exists before passing the file object
            if home_record.hero_image:
                validated_home['hero_image'] = home_record.hero_image
                validated_home['image_alt_text'] = home_record.image_alt_text
                
            # VALIDATION: Pass services text if they exist
            if home_record.services_label:
                validated_home['services_label'] = home_record.services_label
            
            if home_record.services_heading_main:
                validated_home['services_heading_main'] = home_record.services_heading_main
            
            if home_record.services_heading_highlight:
                validated_home['services_heading_highlight'] = home_record.services_heading_highlight
        
        validated_technologies = []
        for tech in all_technologies:
            safe_tech = {
                'name': '',
                'logo': None,
                'order': 0 
            }
            if tech:
                if tech.name:
                    safe_tech['name'] = tech.name
                if tech.logo:
                    safe_tech['logo'] = tech.logo
                if tech.order is not None:
                    safe_tech['order'] = tech.order
                    
            validated_technologies.append(safe_tech)

        # 3. Save this finalized, safe data into the cache for 24 hours (86400 seconds)
        cache.set('home_page_data', validated_home, 86400)
        cache.set('services_data', all_services, 86400)
        cache.set('tech_data', validated_technologies, 86400)
    if request.user.is_authenticated:
        primary_text = validated_home['study_notes_btn_text']
        primary_link = validated_home['study_notes_btn_link']
    else:
        primary_text = validated_home['primary_btn_text']
        primary_link = validated_home['primary_btn_link']

    context = {
        'services': all_services,
        'technologies': validated_technologies,
        'home': validated_home, # Send the validated dictionary instead of the raw database object
        'primary_text': primary_text, 
        'primary_link': primary_link,
    }
    
    return render(request, 'index.html', context)

@never_cache
def ai_tutor_page(request):
    # ==========================================
    # 1. PAGE TITLE CACHING
    # ==========================================
    cached_title = cache.get('ai_tutor_page_title')
    page_id = cache.get('ai_tutor_page_id')
    if not cached_title or not page_id:
        page_data = AITutorPage.objects.first()
        cached_title = page_data.page_title if page_data and page_data.page_title else "AI Tutor – Core Learning Tools"
        page_id = page_data.id if page_data else None
        cache.set('ai_tutor_page_title', cached_title, 86400)
        cache.set('ai_tutor_page_id', page_id, 86400)

    # ==========================================
    # 2. INDIVIDUAL TOOL CACHING
    # ==========================================
    # Step A: Get a lightweight list of all current tool IDs from the database
    if page_id:
        # We filter using page_id, so we don't need the page_data object!
        tool_ids = list(AITool.objects.filter(page_id=page_id).values_list('id', flat=True))
    else:
        tool_ids = []
    
    # Step B: Generate the cache keys we expect (e.g., ['ai_tool_1', 'ai_tool_2'])
    cache_keys = [f'ai_tool_{tid}' for tid in tool_ids]
    
    # Step C: Ask the cache for all these keys at once (Very fast)
    cached_tools_dict = cache.get_many(cache_keys)
    
    # Step D: Figure out which IDs were NOT in the cache
    missing_ids = [
        tid for tid in tool_ids 
        if f'ai_tool_{tid}' not in cached_tools_dict
    ]
    
    # Step E: Fetch ONLY the missing tools from the database
    if missing_ids:
        missing_tools = AITool.objects.filter(id__in=missing_ids)
        
        # Prepare them to be saved to the cache in bulk
        tools_to_cache = {f'ai_tool_{tool.id}': tool for tool in missing_tools}
        
        # Save the missing ones to the cache for 24 hours
        cache.set_many(tools_to_cache, 86400)
        
        # Merge the newly fetched tools into our main dictionary
        cached_tools_dict.update(tools_to_cache)

    # Step F: Reconstruct the final list
    # Because dictionaries lose order, we must sort them back into their proper 
    # display sequence using the 'order' field you set up in your models!
    final_tools_list = list(cached_tools_dict.values())
    final_tools_list.sort(key=lambda t: (t.order, t.id))

    # ==========================================
    # 3. RENDER TEMPLATE
    # ==========================================
    context = {
        'page_title': cached_title,
        'ai_tools': final_tools_list
    }
    
    return render(request, 'ai-tutor.html', context)

@never_cache
def timetable_page(request):
    # ==========================================
    # 1. CLASS & PERIOD CACHING
    # ==========================================

    # Cache all days (the X-Axis of our grid)
    all_days = cache.get('all_days_data')
    if not all_days:
        all_days = list(DayOfWeek.objects.all().order_by('order'))
        cache.set('all_days_data', all_days, 86400)
    
    days_headers = [day.name for day in all_days]

    # Cache all classes for the dropdown menu
    all_classes = cache.get('all_classes_data')
    if not all_classes:
        all_classes = list(ClassGroup.objects.all())
        cache.set('all_classes_data', all_classes, 86400)

    # Cache all periods (the Y-axis of our grid)
    all_periods = cache.get('all_periods_data')
    if not all_periods:
        all_periods = list(PeriodTime.objects.all().order_by('start_time'))
        cache.set('all_periods_data', all_periods, 86400)

    # Determine which class is currently selected via URL param
    class_id = request.GET.get('class_id')
    active_class = None
    
    if class_id and all_classes:
        # Fast lookup in the cached list
        active_class = next((c for c in all_classes if str(c.id) == str(class_id)), None)
    
    # Fallback to the first class if none selected or invalid ID
    if not active_class and all_classes:
        active_class = all_classes[0]

    active_class_id = active_class.id if active_class else None

    # ==========================================
    # 2. SAFE DICTIONARY INITIALIZATION
    # ==========================================
    # This guarantees the template never crashes, even if the database is completely empty.
    validated_timetable = {
        'class_name': '',
        'class_id': active_class_id,
        'days_headers': days_headers,
        'grid': []
    }

    # Perform Backend Validation for the class header
    if active_class:
        if active_class.name:
            validated_timetable['class_name'] = active_class.name

    # ==========================================
    # 3. INDIVIDUAL TIMETABLE ENTRY CACHING
    # ==========================================
    # Step A: Get a lightweight list of all current entry IDs for this specific class
    if active_class_id:
        entry_ids = list(TimetableEntry.objects.filter(class_group_id=active_class_id).values_list('id', flat=True))
    else:
        entry_ids = []

    # Step B: Generate the cache keys we expect (e.g., ['tt_entry_1', 'tt_entry_2'])
    cache_keys = [f'tt_entry_{eid}' for eid in entry_ids]

    # Step C: Ask the cache for all these keys at once (Very fast)
    cached_entries_dict = cache.get_many(cache_keys)

    # Step D: Figure out which IDs were NOT in the cache
    missing_ids = [
        eid for eid in entry_ids 
        if f'tt_entry_{eid}' not in cached_entries_dict
    ]

    # Step E: Fetch ONLY the missing entries from the database
    if missing_ids:
        # Use select_related to prevent N+1 queries when accessing the teacher/period later
        missing_entries = TimetableEntry.objects.select_related('teacher', 'period', 'subject').prefetch_related('days').filter(id__in=missing_ids)
        
        # Prepare them to be saved to the cache in bulk
        entries_to_cache = {f'tt_entry_{entry.id}': entry for entry in missing_entries}
        
        # Save the missing ones to the cache for 24 hours
        cache.set_many(entries_to_cache, 86400)
        
        # Merge the newly fetched entries into our main dictionary
        cached_entries_dict.update(entries_to_cache)

    # Step F: Create a lookup map (O(1) complexity) to easily place entries into the HTML grid
    final_entries_list = list(cached_entries_dict.values())
    entry_map = {}
    for e in final_entries_list:
        for day_obj in e.days.all():
            entry_map[(e.period_id, day_obj.name)] = e

    # ==========================================
    # 4. GRID CONSTRUCTION & FINAL VALIDATION
    # ==========================================
    timetable_grid = []
    
    for p in all_periods:
        # Validate time formatting
        start = p.start_time.strftime('%H:%M') if p.start_time else ''
        end = p.end_time.strftime('%H:%M') if p.end_time else ''
        
        row_data = {
            'period_name': p.name if p.name else '',
            'time_range': f"{start} - {end}" if start and end else '',
            'is_lunch': p.is_lunch,
            'days': []
        }
        
        if not p.is_lunch:
            for day in validated_timetable['days_headers']:
                entry = entry_map.get((p.id, day))
                
                # Safe defaults for missing lectures
                teacher_name = ''
                subject_name = ''
                
                # VALIDATION: Safely extract teacher and subject
                if entry:
                    if entry.teacher and entry.teacher.name:
                        teacher_name = f"({entry.teacher.name})"
                    if entry.subject and entry.subject.name:
                        subject_name = entry.subject.name
                    else:
                        subject_name = 'Free Period'
                        
                row_data['days'].append({
                    'day_name': day,
                    'teacher': teacher_name,
                    'subject': subject_name
                })
                
        timetable_grid.append(row_data)

    # Assign the finalized, validated grid to our safe dictionary
    validated_timetable['grid'] = timetable_grid

    # ==========================================
    # 5. RENDER TEMPLATE
    # ==========================================
    context = {
        'classes': all_classes,
        'timetable': validated_timetable, # Send the fully validated dictionary, not raw objects
    }
    
    return render(request, 'time_table.html', context)

@never_cache
def manage_timetable(request):
    if request.method == 'POST':
        action = request.POST.get('action')

        try:
            # --- DAY OF WEEK ---
            if action == 'create_day':
                DayOfWeek.objects.create(name=request.POST.get('name'), order=request.POST.get('order', 0))
                messages.success(request, "Day added.")
            elif action == 'delete_day':
                DayOfWeek.objects.get(id=request.POST.get('id')).delete()
                messages.success(request, "Day deleted.")

            # --- SUBJECT ---
            elif action == 'create_subject':
                Subject.objects.create(name=request.POST.get('name'))
                messages.success(request, "Subject added.")
            elif action == 'delete_subject':
                Subject.objects.get(id=request.POST.get('id')).delete()
                messages.success(request, "Subject deleted.")

            # --- CLASS GROUP ---
            elif action == 'create_class':
                ClassGroup.objects.create(name=request.POST.get('name'))
                messages.success(request, "Class added.")
            elif action == 'delete_class':
                ClassGroup.objects.get(id=request.POST.get('id')).delete()
                messages.success(request, "Class deleted.")

            # --- PERIOD TIME ---
            elif action == 'create_period':
                PeriodTime.objects.create(
                    name=request.POST.get('name'),
                    start_time=request.POST.get('start_time'),
                    end_time=request.POST.get('end_time'),
                    is_lunch=request.POST.get('is_lunch') == 'on'
                )
                messages.success(request, "Period added.")
            elif action == 'delete_period':
                PeriodTime.objects.get(id=request.POST.get('id')).delete()
                messages.success(request, "Period deleted.")

            # --- TEACHER ---
            elif action == 'create_teacher':
                teacher = Teacher.objects.create(name=request.POST.get('name'))
                teacher.subjects.set(request.POST.getlist('subjects'))
                messages.success(request, "Teacher added.")
            elif action == 'delete_teacher':
                Teacher.objects.get(id=request.POST.get('id')).delete()
                messages.success(request, "Teacher deleted.")

            # --- TIMETABLE ENTRY ---
            elif action == 'create_entry':
                new_entry = TimetableEntry.objects.create(
                    class_group_id=request.POST.get('class_group'),
                    period_id=request.POST.get('period'),
                    teacher_id=request.POST.get('teacher') or None,
                    subject_id=request.POST.get('subject') or None
                )
                new_entry.days.set(request.POST.getlist('days'))
                messages.success(request, "Timetable entry created.")
            elif action == 'delete_entry':
                entry_id = request.POST.get('id')
                day_id = request.POST.get('day_id') # Capture the specific day
                
                entry = TimetableEntry.objects.get(id=entry_id)
                
                if day_id:
                    # Remove only the specific day from this lecture
                    day_to_remove = DayOfWeek.objects.get(id=day_id)
                    entry.days.remove(day_to_remove)
                    
                    # If there are no days left, delete the orphaned entry completely
                    if entry.days.count() == 0:
                        entry.delete()
                        messages.success(request, "Lecture entry completely removed.")
                    else:
                        messages.success(request, f"Lecture removed from {day_to_remove.name}.")
                else:
                    # Fallback just in case
                    entry.delete()
                    messages.success(request, "Timetable entry deleted.")

        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")
        cache.clear()
        return redirect('manage_timetable')

    # GET REQUEST: Fetch all data
    all_days = DayOfWeek.objects.all().order_by('order')
    all_periods = PeriodTime.objects.all().order_by('start_time')
    all_classes = ClassGroup.objects.all().order_by('name')
    teachers = Teacher.objects.prefetch_related('subjects').order_by('name')
    entries = TimetableEntry.objects.select_related('class_group', 'period', 'teacher', 'subject').prefetch_related('days')
    
    # ---------------------------------------------------------------------
    # NEW: Build the 2D Grid Structure for the Management Dashboard
    # ---------------------------------------------------------------------
    entry_map = {}
    for entry in entries:
        for day in entry.days.all():
            # Map entry by (class_id, period_id, day_id)
            entry_map[(entry.class_group_id, entry.period_id, day.id)] = entry

    grouped_timetables = []
    for cls in all_classes:
        grid = []
        for p in all_periods:
            row_data = {'period': p, 'days': []}
            if not p.is_lunch:
                for d in all_days:
                    row_data['days'].append({
                        'day': d,
                        'entry': entry_map.get((cls.id, p.id, d.id))
                    })
            grid.append(row_data)
        
        grouped_timetables.append({
            'class_info': cls,
            'grid': grid
        })

    # Teacher JSON for the dropdown
    teacher_subjects_map = {}
    for teacher in teachers:
        teacher_subjects_map[teacher.id] = [
            {'id': sub.id, 'name': sub.name} for sub in teacher.subjects.all()
        ]

    context = {
        'days': all_days,
        'subjects': Subject.objects.all().order_by('name'),
        'classes': all_classes,
        'periods': all_periods,
        'teachers': teachers,
        'grouped_timetables': grouped_timetables, # Pass the new 2D grid
        'teacher_subjects_json': teacher_subjects_map
    }
    
    return render(request, 'manage_timetable.html', context)

# ---------------------------------------------------------
# VIEW 1: Dedicated view for the highly customized Coding folder
# ---------------------------------------------------------
def coding_directory_view(request, path="", base_folder="Interview"):
    # 1. Admin Protection
    # if not (request.user.is_authenticated and request.user.is_staff):
    #     return HttpResponse("Permission Denied: Admin access required.", status=403)
    is_download_request = (request.method == 'POST' and request.POST.get('action') == 'download')
    if is_download_request:
        path = path.rstrip('/')
    document_root = os.path.join(BASE_DIR, base_folder)
    full_path = os.path.join(document_root, path)

    # Prevent directory traversal attacks (e.g., trying to access ../../etc/passwd)
    if not os.path.abspath(full_path).startswith(os.path.abspath(document_root)):
        return HttpResponse("Permission Denied.", status=403)

    if not os.path.exists(full_path):
        return HttpResponse("Not Found", status=404)

    if is_download_request:
        if os.path.isfile(full_path):
            return FileResponse(open(full_path, 'rb'), as_attachment=True, filename=os.path.basename(full_path))

    # 2. Handle Jupyter Notebooks
    if full_path.endswith('.ipynb'):
        # If the iframe is requesting the raw notebook content
        if request.GET.get('raw') == 'true':
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    notebook_node = nbformat.read(f, as_version=4)
                html_exporter = HTMLExporter()
                (body, resources) = html_exporter.from_notebook_node(notebook_node)
                return HttpResponse(body)
            except Exception as e:
                return HttpResponse(f"Error rendering notebook: {e}", status=500)
        
        # If the user just clicked the link, serve the Cognilume wrapper
        else:
            # Dynamically calculate the parent directory
            parent_dir = os.path.dirname(path)
            
            # If inside a subfolder (like Strings), go to /Interview/Strings/
            # If already in the root, go to /Interview/
            back_url = f"/{base_folder}/{parent_dir}/" if parent_dir else f"/{base_folder}/"
            # --- CHANGED: Clean the file name for display ---
            raw_name = os.path.basename(full_path)
            clean_name = os.path.splitext(raw_name)[0].replace('_', ' ').replace('-', ' ').title()

            context = {
                'file_name': clean_name,
                'current_path': path,
                'back_url': back_url,
                'base_folder': base_folder
            }
            return render(request, 'notebook_view.html', context)
    
    # 3. Handle Directories (The Custom UI)
    if os.path.isdir(full_path):
        clean_path = path.strip('/')
        parent_path = os.path.dirname(clean_path) if clean_path else None
        if clean_path:
            formatted_topic = clean_path.replace('_', ' ').replace('-', ' ').replace('/', ' - ').title()
            page_title = f"📂 {formatted_topic}"
        else:
            display_name = base_folder.replace('-', ' ').title()
            page_title = f"📚 {display_name}"
        
        directories = []
        files = []
        
        try:
            for item in sorted(os.listdir(full_path)):
                if item.startswith('.'):
                    continue
                item_path = os.path.join(full_path, item)
                if os.path.isdir(item_path):
                    clean_dir_name = item.replace('_', ' ').replace('-', ' ').title()
                    directories.append({
                        'real_name': item,
                        'display_name': clean_dir_name
                    })
                else:
                    clean_name = os.path.splitext(item)[0].replace('_', ' ').replace('-', ' ').title()
                    files.append({
                        'real_name': item,
                        'display_name': clean_name
                    })
        except Exception as e:
            return HttpResponse(f"Error reading directory: {e}", status=500)

        context = {
            'current_path': clean_path,
            'parent_path': parent_path,
            'directories': directories,
            'files': files,
            'base_folder': base_folder,
            'page_title': page_title,
        }
        return render(request, 'coding_index.html', context)
    
    # 4. Handle regular files (.py, .txt, etc.)
    return serve(request, path, document_root=document_root)


# ---------------------------------------------------------
# VIEW 2: Simple, lightweight view for CSS, JS, and Images
# ---------------------------------------------------------
def serve_static(request, folder, path):
    if folder in STATIC_FOLDERS:
        return serve(request, path, document_root=STATIC_FOLDERS[folder])
    else:
        return HttpResponse("Not Found", status=404)

# Serve dynamic HTML files
def serve_html(request, html_file='index.html'):  # default to index.html
    # Automatically append .html if not present
    print(get_token(request))
    if not html_file.endswith('.html'):
        html_file += '.html'
    # Build absolute path
    html_path = os.path.join(BASE_DIR, '../ImageWebsite/HtmlWebsite/Html/', html_file)
    html_path = os.path.normpath(html_path)  # normalize path

    # Debug: print path
    print(f"Base Dir: {BASE_DIR}")
    print(f"Loading HTML file: {html_path}")

    # Check if file exists
    if os.path.exists(html_path):
        # with open(html_path, 'r', encoding='utf-8') as f:
        #     content = f.read()
        # return HttpResponse(content)
        template = loader.get_template(html_file)
        return HttpResponse(template.render({}, request))
    else:
        return HttpResponse(f"HTML file not found: {html_file}", status=404)

def robots_txt(request):
    path = os.path.join(
        BASE_DIR,
        "../ImageWebsite/HtmlWebsite/robots.txt"
    )

    return FileResponse(
        open(path, "rb"),
        content_type="text/plain",
    )

def ads_txt(request):
    path = os.path.join(
        BASE_DIR,
        "../ImageWebsite/HtmlWebsite/ads.txt"
    )

    return FileResponse(
        open(path, "rb"),
        content_type="text/plain",
    )

def predict_image_old(img_file):
    img = Image.open(img_file)
    img = img.resize((200, 200))  # adjust size as per training
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    result = saved_model.predict(img_array)
    return "Dog" if result >= 0.5 else "Cat"

def predict_image(img_file):
    img = Image.open(img_file)
    img = img.resize((200, 200))      # same size as training
    img_array = image.img_to_array(img)   # DO NOT divide by 255
    img_array = np.expand_dims(img_array, axis=0)
    result = saved_animal_model.predict(img_array)
    pred_idx = np.argmax(result)          # pick top predicted class
    return class_names[pred_idx]          # return class name


@csrf_exempt
def upload_and_predict(request):
    print("COOKIES:", request.COOKIES)
    print("POST csrf:", request.POST.get('csrfmiddlewaretoken'))
    # Path to your HTML file
    html_path = os.path.join(BASE_DIR, '../ImageWebsite/HtmlWebsite/Html/', "animal_classifier.html")
    if not os.path.exists(html_path):
        return HttpResponse("HTML file not found", status=404)
    context = {}  # Variables for the template

    if request.method == "POST" and request.FILES.get("image"):
        img_file = request.FILES["image"]
        prediction = predict_image(img_file)
        
        # Save to session and redirect instead of rendering directly
        request.session['prediction_result'] = f"Prediction: {prediction}"
        return redirect(request.path)

    # Fetch the result from the session and clear it using .pop()
    context["result"] = request.session.pop('prediction_result', "")
    return render(request, "animal_classifier.html", context)

def contact_page(request):
    if request.method == "POST":
        # 1. The Honeypot Check (Instant rejection, no API call)
        if request.POST.get("website_url"):
            messages.error(request, "✖ Invalid submission detected.")
            return redirect('/contact/')
        # Get the user's IP address (handles local and Nginx proxy IPs)
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        ip = x_forwarded_for.split(',')[0] if x_forwarded_for else request.META.get('REMOTE_ADDR')
        
        cache_key = f"contact_limit_{ip}"
        
        # Check if this IP submitted recently
        if cache.get(cache_key):
            messages.error(request, "✖ You are submitting too fast. Please wait for 2 minutes.")
            return redirect('/contact/')
        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("subject")
        message = request.POST.get("message")

        # Grab the token from the frontend
        recaptcha_response = request.POST.get('g-recaptcha-response')

        if not recaptcha_response:
            messages.error(request, "✖ Please check the 'I am not a robot' box.")
        else:
            # Verify with Google
            url = 'https://www.google.com/recaptcha/api/siteverify'
            values = {
                'secret': settings.RECAPTCHA_PRIVATE_KEY,
                'response': recaptcha_response
            }
            data = urllib.parse.urlencode(values).encode('utf-8')
            req = urllib.request.Request(url, data=data)
            try:
                response = urllib.request.urlopen(req)
                result = json.loads(response.read().decode())
                
                if result.get('success'):
                    # Token is valid, save to DB
                    ContactMessage.objects.create(
                        name=name,
                        email=email,
                        subject=subject,
                        message=message
                    )
                    messages.success(request, "✔ Message sent successfully!")
                    # Set the cache for this IP (prevents re-submit for 60 seconds)
                    cache.set(cache_key, True, 120)
                else:
                    messages.error(request, "✖ Invalid reCAPTCHA. Please try again.")
            except Exception:
                messages.error(request, "✖ reCAPTCHA verification failed. Please try again later.")
        return redirect('/contact/')
    return render(request, "contact.html", {"recaptcha_site_key": settings.RECAPTCHA_PUBLIC_KEY})

def register_page(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        dob = request.POST.get("dob")
        phone = request.POST.get("phone")
        
        profile_upload = request.FILES.get("profile")

        if UserAccount.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect("register")

        try:
            # transaction.atomic() ensures "All or Nothing". 
            # If anything inside this block fails, the database rolls back entirely.
            with transaction.atomic():
                
                # 1. Process the image in memory FIRST (No database connection yet)
                final_profile = None
                if profile_upload:
                    img = Image.open(profile_upload).convert("RGBA")
                    buffer = BytesIO()
                    img.save(buffer, format="PNG")
                    # The name 'temp.png' here will be overridden by your user_profile_path
                    final_profile = ContentFile(buffer.getvalue(), name="temp.png")

                # 2. Pass EVERYTHING at once to create_user!
                UserAccount.objects.create_user(
                    email=email,
                    name=name,
                    password=password,
                    dob=dob,
                    phone=phone,
                    profile=final_profile # Now we can pass it safely!
                )

        except Exception as e:
            # If the image was corrupted or the database failed, we catch it here.
            # NO user was created.
            messages.error(request, "An error occurred during registration. Please try again.")
            return redirect("register")

        # If we reach here, the atomic transaction was a 100% success.
        messages.success(request, "Account created successfully!")
        return redirect("login")

    return render(request, "register.html")


def login_page(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = authenticate(request, email=email, password=password)

        if user is None:
            messages.error(request, "Invalid email or password.")
            return redirect("login")

        login(request, user)
        return redirect("/")

    return render(request, "login.html")


def logout_page(request):
    logout(request)
    return redirect("/")

def forgot_password(request):
    if request.method == "POST":
        # 1. Get IP address and set cache key
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        ip = x_forwarded_for.split(',')[0] if x_forwarded_for else request.META.get('REMOTE_ADDR')
        cache_key = f"forgot_password_limit_{ip}"
        # 2. Check if this IP submitted recently
        if cache.get(cache_key):
            messages.error(request, "✖ You are submitting too fast. Please wait for 3 minutes.")
            return redirect('/forgot-password/')
        else:
            email = request.POST.get("email")
            recaptcha_response = request.POST.get('g-recaptcha-response')
            if not recaptcha_response:
                messages.error(request, "✖ Please check the 'I am not a robot' box.")
            else:
                # 3. Verify with Google using urllib
                url = 'https://www.google.com/recaptcha/api/siteverify'
                values = {
                    'secret': settings.RECAPTCHA_PRIVATE_KEY,
                    'response': recaptcha_response
                }
                data = urllib.parse.urlencode(values).encode('utf-8')
                req = urllib.request.Request(url, data=data)
                try:
                    response = urllib.request.urlopen(req)
                    result = json.loads(response.read().decode())
                    
                    if result.get('success'):
                        try:
                            user = UserAccount.objects.get(email=email)
                            # Create password reset token
                            uid = urlsafe_base64_encode(force_bytes(user.pk))
                            token = default_token_generator.make_token(user)

                            reset_link = request.build_absolute_uri(
                                f"/reset-password/{uid}/{token}/"
                            )

                            # Send email
                            # 1. Access the file (assuming Email_utils.py is in the same folder as views.py)
                            document_root = STATIC_FOLDERS['AIModel']
                            full_path = os.path.join(document_root, 'Email_Utils.py')

                            if not os.path.exists(full_path):
                                messages.error(request, "✖ Email utility file not found.")
                                return redirect('/forgot-password/')

                            # 2. Dynamically load and execute the python file from that path
                            spec = importlib.util.spec_from_file_location("Email_Utils", full_path)
                            email_utils = importlib.util.module_from_spec(spec)
                            spec.loader.exec_module(email_utils)
                            
                            # 3. Call the email sending function from the loaded file
                            email_utils.send_password_reset_email(email, reset_link)

                            messages.success(request, "✔ A reset link has been sent to your email.")
                            # 4. Set the cache timer on successful submission (180 seconds)
                            cache.set(cache_key, True, 180)
                        except UserAccount.DoesNotExist:
                            messages.error(request, "✖ No account found with this email.")
                    else:
                        messages.error(request, "✖ Invalid reCAPTCHA. Please try again.")
                        
                except Exception:
                    messages.error(request, "✖ reCAPTCHA verification failed. Please try again later.")
        return redirect('/forgot-password/')
    return render(request, "forgot_password.html", {"recaptcha_site_key": settings.RECAPTCHA_PUBLIC_KEY})

def reset_password(request, uidb64, token):
    error = None
    success = None

    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = UserAccount.objects.get(pk=uid)
    except:
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == "POST":
            new_password = request.POST.get("password")
            user.set_password(new_password)
            user.save()

            success = "Your password has been reset successfully!"
            return render(request, "reset_password.html", {"success": success})

        return render(request, "reset_password.html")

    else:
        error = "Invalid or expired password reset link."
        return render(request, "reset_password.html", {"error": error})


def feedback_page(request):
    success = False

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        issue_type = request.POST.get("issue_type")
        subject = request.POST.get("subject")
        description = request.POST.get("description")

        Feedback.objects.create(
            name=name,
            email=email,
            issue_type=issue_type,
            subject=subject,
            description=description
        )

        success = True

    return render(request, "feedback.html", {"success": success})

def blog_page(request, category_slug=None):
    # Fetch all blogs, ordered by newest date first
    blogs_list = BlogPost.objects.all().order_by('-published_at')
    # Define the default SEO fallback strings in the backend
    seo_data = {
        'title': "Blog | Cognilume", 
        'description': "Explore Cognilume's latest articles, tutorials, and insights on Artificial Intelligence, Machine Learning, Web Development, Django, Cloud Computing, and modern technology.",
        'keywords': "Cognilume Blog, AI Articles, Artificial Intelligence, Machine Learning, Deep Learning, Web Development, Django Tutorials, Cloud Computing, Programming Tutorials, Technology Articles",
        'og_title': "Cognilume Blog | AI, Technology & Programming",
        'og_description': "Discover practical articles, tutorials, and insights on AI, Machine Learning, Web Development, Django, Cloud Computing, programming, and emerging technologies.",
        'og_url': request.build_absolute_uri() # Automatically generates the full current URL
    }
    # If a category was clicked, filter the blogs
    if category_slug:
        current_category = get_object_or_404(BlogCategory, slug=category_slug)
        blogs_list = blogs_list.filter(category__slug=category_slug)
        if current_category.meta_title:
            seo_data['title'] = current_category.meta_title
        if current_category.meta_description:
            seo_data['description'] = current_category.meta_description
        if current_category.meta_keywords:
            seo_data['keywords'] = current_category.meta_keywords
        if current_category.og_title:
            seo_data['og_title'] = current_category.og_title
        if current_category.og_description:
            seo_data['og_description'] = current_category.og_description
    
    # Set up Pagination: Show 6 blogs per page (adjust this number as you like)
    paginator = Paginator(blogs_list, 6) 
    
    # Get the page number from the URL (e.g., /blog/?page=2)
    page_number = request.POST.get('page') or request.GET.get('page')
    
    # Get the specific blogs for the requested page
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'seo': seo_data
    }
    return render(request, "blog.html", context)

def blog_detail(request, slug):
    # Tries to get the blog with this ID, or shows 404 error if not found
    blog_post = get_object_or_404(BlogPost, slug=slug)
    
    return render(request, 'blog_detail.html', {'blog': blog_post})

@csrf_exempt
def process_text(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=400)

    data = json.loads(request.body)
    text = data.get("text", "")

    print("User said:", text)

    # Example logic
    if "jarvis" in text.lower():
        reply = "Yes, how can I help you?"
    else:
        reply = "Hey Pragya"

    # TODO: save to DB / call AI model here

    return JsonResponse({
        "reply": reply
    })

@csrf_exempt
def c_compiler_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            code = data.get('code', '')
            ip = get_client_ip(request)
            location = get_location_from_ip(ip)
            # Safety check to prevent compiling empty code
            if not code.strip():
                return JsonResponse({
                    "status": "error", 
                    "output": "Error: Please write some C code before running."
                })

            # 1. Access the file using your exact path structure
            document_root = STATIC_FOLDERS['AIModel'] 
            full_path = os.path.join(document_root, 'C_Compiler_Backend.py')

            if not os.path.exists(full_path):
                return JsonResponse({"status": "error", "output": "Backend compiler file not found."})

            # 2. Dynamically load and execute the python file from that path
            spec = importlib.util.spec_from_file_location("C_Compiler_Backend", full_path)
            c_backend = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(c_backend)

            # 3. Run the function from the dynamically loaded file
            result = c_backend.execute_c_code(code)

            # Save the run to the database
            CodeExecution_C.objects.create(
                user=request.user if request.user.is_authenticated else None,
                code=code,
                output=result.get('output', ''),
                ip_address=ip,
                city=location.get("city") if location else None,
                state=location.get("region") if location else None,
                country=location.get("country") if location else None,
            )

            return JsonResponse(result)
        except Exception as e:
            return JsonResponse({"status": "error", "output": str(e)})

    return render(request, 'c_compiler.html')

@login_required
def save_code(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            code_content = data.get('code', '')
            
            # Update existing code or create a new entry if it doesn't exist
            saved_code, created = UserSavedCCode.objects.get_or_create(user=request.user)
            saved_code.code = code_content
            saved_code.save()
            
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Invalid request method'}, status=400)

@login_required
def load_code(request):
    if request.method == 'GET':
        try:
            saved_code = UserSavedCCode.objects.get(user=request.user)
            return JsonResponse({'code': saved_code.code})
        except UserSavedCCode.DoesNotExist:
            # If the user hasn't saved anything yet, return an empty string
            return JsonResponse({'code': ''}) 
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Invalid request method'}, status=400)

@csrf_exempt
def save_execution(request):
    if request.method == "POST":

        code = request.POST.get("code_input", "")
        output = request.POST.get("code_output", "")
        ip = get_client_ip(request)
        location = get_location_from_ip(ip)
        CodeExecution.objects.create(
            user=request.user if request.user.is_authenticated else None,
            code=code,
            output=output,
            ip_address=ip,
            city=location.get("city") if location else None,
            state=location.get("region") if location else None,
            country=location.get("country") if location else None,
        )

        return JsonResponse({"status": "saved", "ip": ip})

    return JsonResponse({"status": "invalid", "ip": ip}, status=400)

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def get_location_from_ip(ip):
    try:
        g = GeoIP2()
        city = g.city(ip)

        return {
            "city": city.get("city"),
            "region": city.get("region"),        # State
            "country": city.get("country_name"),
        }
    except Exception as e:
        print("GeoIP error:", e)
        return {
            "city": None,
            "region": None,
            "country": None,
        }

@csrf_exempt
def summarize_text(request):

    if request.method == "POST":

        try:
            data = json.loads(request.body)
            text = data.get("text", "")

            summary = AI_Notes_model.summarize_notes(text)
            bullets = AI_Notes_model.bullet_summary(summary)
            keywords = AI_Notes_model.extract_keywords(text)

            return JsonResponse({
                "summary": summary,
                "bullets": bullets,
                "keywords": keywords
            })

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request"}, status=400)

@csrf_exempt
def stream_summary(request):

    text = request.GET.get("text", "")

    def event_stream():

        summary = AI_Notes_model.summarize_notes(text)

        for char in summary:
            yield f"data: {char}\n\n"
            time.sleep(0.01)

        yield "data: [END]\n\n"

    return StreamingHttpResponse(
        event_stream(),
        content_type="text/event-stream"
    )

def privacy_policy_view(request):
    # Fetch the first privacy policy object, or None if it doesn't exist yet
    policy = PrivacyPolicy.objects.first()
    
    context = {
        'policy': policy
    }
    return render(request, 'privacy_policy.html', context)

# ==========================================
# PRAGYASAVARNA ERP VIEWS (100% DB-DRIVEN)
# ==========================================

def _calc_growth(current, previous):
    if not previous or float(previous) == 0:
        return None
    pct = round(((float(current) - float(previous)) / float(previous)) * 100, 1)
    sign = '+' if pct >= 0 else ''
    return {'label': f"{sign}{pct}%", 'is_up': pct >= 0}


def _get_prev_month_year(today):
    if today.month == 1:
        return today.year - 1, 12
    return today.year, today.month - 1


def _get_erp_shell_context(request):
    """Shared real DB branding + user context for both Dashboard and Sub-module views."""
    company = ERPCompanySettings.objects.filter(is_active=True).first() or ERPCompanySettings.objects.first()
    context = {
        'company_name': company.company_name if company else '',
        'company_tagline': company.company_tagline if company else '',
        'erp_title': company.erp_title if company else '',
        'erp_subtitle': company.erp_subtitle if company else '',
        'company_logo': company.logo.url if (company and company.logo) else None,
        'hero_banner': company.hero_banner.url if (company and company.hero_banner) else None,
        'has_unread_alerts': ERPAlert.objects.filter(is_read=False).exists(),
        'last_sync': timezone.localtime().strftime('%d %b %Y, %H:%M'),
    }
    if request.user.is_authenticated:
        context['user_display_name'] = request.user.name
        emp_profile = getattr(request.user, 'erp_employee_profile', None)
        context['user_role'] = emp_profile.designation if emp_profile else ('Admin' if request.user.is_staff else 'Member')
    else:
        context['user_display_name'] = ''
        context['user_role'] = ''
    return context


def _build_production_series(period='month'):
    today = timezone.localdate()
    if period == 'quarter':
        q_start_month = ((today.month - 1) // 3) * 3 + 1
        months = [q_start_month, q_start_month + 1, q_start_month + 2]
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        labels = [month_names[m - 1] for m in months]
        target = [0, 0, 0]
        actual = [0, 0, 0]
        orders = ERPProductionOrder.objects.filter(start_date__year=today.year, start_date__month__in=months)
        for o in orders:
            idx = o.start_date.month - q_start_month
            target[idx] += o.target_quantity
            actual[idx] += o.produced_quantity
        return {'labels': labels, 'target': target, 'actual': actual}

    if period == 'year':
        labels = ['Q1', 'Q2', 'Q3', 'Q4']
        target = [0, 0, 0, 0]
        actual = [0, 0, 0, 0]
        orders = ERPProductionOrder.objects.filter(start_date__year=today.year)
        for o in orders:
            idx = (o.start_date.month - 1) // 3
            target[idx] += o.target_quantity
            actual[idx] += o.produced_quantity
        return {'labels': labels, 'target': target, 'actual': actual}

    # Default: 'month' broken into 4 weeks
    labels = ['Week 1', 'Week 2', 'Week 3', 'Week 4']
    target = [0, 0, 0, 0]
    actual = [0, 0, 0, 0]
    orders = ERPProductionOrder.objects.filter(start_date__year=today.year, start_date__month=today.month)
    for o in orders:
        idx = min(3, (o.start_date.day - 1) // 7)
        target[idx] += o.target_quantity
        actual[idx] += o.produced_quantity
    return {'labels': labels, 'target': target, 'actual': actual}


@never_cache
def erp_dashboard(request):
    cached_erp = cache.get('erp_dashboard_data')

    if not cached_erp:
        today = timezone.localdate()
        prev_year, prev_month = _get_prev_month_year(today)

        # 1. KPI Aggregations (Strict DB only, 0 if empty)
        total_produced = ERPProductionOrder.objects.aggregate(total=Sum('produced_quantity'))['total'] or 0
        curr_month_prod = ERPProductionOrder.objects.filter(
            start_date__year=today.year, start_date__month=today.month
        ).aggregate(total=Sum('produced_quantity'))['total'] or 0
        prev_month_prod = ERPProductionOrder.objects.filter(
            start_date__year=prev_year, start_date__month=prev_month
        ).aggregate(total=Sum('produced_quantity'))['total'] or 0

        total_sales_raw = ERPSalesOrder.objects.aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
        total_sales_lakhs = round(float(total_sales_raw) / 100000, 2)
        curr_month_sales = ERPSalesOrder.objects.filter(
            order_date__year=today.year, order_date__month=today.month
        ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
        prev_month_sales = ERPSalesOrder.objects.filter(
            order_date__year=prev_year, order_date__month=prev_month
        ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0')

        inventory_items = list(ERPInventoryItem.objects.all())
        inventory_value_raw = sum((item.total_value for item in inventory_items), Decimal('0'))
        if inventory_value_raw > 0:
            raw_val = sum((i.total_value for i in inventory_items if i.category == 'RAW'), Decimal('0'))
            wip_val = sum((i.total_value for i in inventory_items if i.category == 'WIP'), Decimal('0'))
            fin_val = sum((i.total_value for i in inventory_items if i.category == 'FINISHED'), Decimal('0'))
            denom = float(inventory_value_raw)
            inv_split = [
                round(float(raw_val) / denom * 100),
                round(float(wip_val) / denom * 100),
                round(float(fin_val) / denom * 100),
            ]
        else:
            inv_split = [0, 0, 0]
        inventory_lakhs = round(float(inventory_value_raw) / 100000, 2)

        pending_orders = ERPSalesOrder.objects.filter(status__in=['PENDING', 'IN_PRODUCTION']).count()
        curr_month_orders = ERPSalesOrder.objects.filter(order_date__year=today.year, order_date__month=today.month).count()
        prev_month_orders = ERPSalesOrder.objects.filter(order_date__year=prev_year, order_date__month=prev_month).count()

        # 2. Active Production Tracker (None if no active order)
        active_order = ERPProductionOrder.objects.filter(is_completed=False).order_by('-id').first()
        if active_order:
            tracker = {
                'order_number': active_order.order_number,
                'product_name': active_order.product_name,
                'stage_label': active_order.get_current_stage_display().upper(),
                'product_image': active_order.product_image.url if active_order.product_image else None,
                'target_qty': active_order.target_quantity,
                'produced_qty': active_order.produced_quantity,
                'completion_pct': active_order.completion_percentage,
                'stages': [
                    {'name': 'Raw Material', 'pct': active_order.raw_material_pct, 'status': 'done' if active_order.raw_material_pct == 100 else ('active' if active_order.raw_material_pct > 0 else 'pending')},
                    {'name': 'Forging', 'pct': active_order.forging_pct, 'status': 'done' if active_order.forging_pct == 100 else ('active' if active_order.forging_pct > 0 else 'pending')},
                    {'name': 'Heat Treatment', 'pct': active_order.heat_treatment_pct, 'status': 'done' if active_order.heat_treatment_pct == 100 else ('active' if active_order.heat_treatment_pct > 0 else 'pending')},
                    {'name': 'Quality Check', 'pct': active_order.quality_check_pct, 'status': 'done' if active_order.quality_check_pct == 100 else ('active' if active_order.quality_check_pct > 0 else 'pending')},
                    {'name': 'Ready for Dispatch', 'pct': 100 if active_order.is_completed else 0, 'status': 'done' if active_order.is_completed else 'pending'},
                ],
            }
        else:
            tracker = None

        # 3. Alerts & Notifications (Strict DB only)
        alerts = [
            {
                'title': a.title,
                'message': a.message,
                'severity': a.severity.lower(),
                'time_ago': timezone.localtime(a.created_at).strftime('%d %b, %H:%M'),
            }
            for a in ERPAlert.objects.all()[:3]
        ]

        # 4. Sales Chart Series (This Year vs Last Year from DB)
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        sales_curr = [0.0] * 12
        sales_prev = [0.0] * 12
        for so in ERPSalesOrder.objects.filter(order_date__year__in=[today.year, today.year - 1]):
            val_lakhs = round(float(so.total_amount) / 100000, 2)
            if so.order_date.year == today.year:
                sales_curr[so.order_date.month - 1] = round(sales_curr[so.order_date.month - 1] + val_lakhs, 2)
            else:
                sales_prev[so.order_date.month - 1] = round(sales_prev[so.order_date.month - 1] + val_lakhs, 2)

        # 5. Financial Summary & Sparkline (Strict DB only)
        revenue = ERPFinancialRecord.objects.filter(record_type='REVENUE').aggregate(total=Sum('amount'))['total'] or Decimal('0')
        expenses = ERPFinancialRecord.objects.filter(record_type='EXPENSE').aggregate(total=Sum('amount'))['total'] or Decimal('0')
        profit = revenue - expenses

        curr_rev = ERPFinancialRecord.objects.filter(record_type='REVENUE', record_date__year=today.year, record_date__month=today.month).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        prev_rev = ERPFinancialRecord.objects.filter(record_type='REVENUE', record_date__year=prev_year, record_date__month=prev_month).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        curr_exp = ERPFinancialRecord.objects.filter(record_type='EXPENSE', record_date__year=today.year, record_date__month=today.month).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        prev_exp = ERPFinancialRecord.objects.filter(record_type='EXPENSE', record_date__year=prev_year, record_date__month=prev_month).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        fin_month_records = list(
            ERPFinancialRecord.objects.filter(record_date__year=today.year, record_date__month=today.month).order_by('record_date')
        )
        q_start_month = ((today.month - 1) // 3) * 3 + 1
        fin_quarter_records = list(
            ERPFinancialRecord.objects.filter(
                record_date__year=today.year,
                record_date__month__in=[q_start_month, q_start_month + 1, q_start_month + 2]
            ).order_by('record_date')
        )

        def _net_sparkline(records):
            running = 0.0
            pts = []
            for r in records:
                amt = float(r.amount) / 100000
                running += amt if r.record_type == 'REVENUE' else -amt
                pts.append(round(running, 2))
            return pts

        # 6. HR Overview (Strict DB only)
        total_employees = ERPEmployee.objects.filter(is_active=True).count()
        present_today = ERPAttendance.objects.filter(date=today, status='PRESENT').count()
        attendance_pct = round((present_today / total_employees) * 100) if total_employees else 0

        # 7. Dynamic Manager Insights derived from real DB state
        manager_insights = []
        low_stock_count = sum(1 for item in inventory_items if item.is_low_stock)
        if low_stock_count:
            manager_insights.append(f"{low_stock_count} inventory item(s) at or below reorder level.")
        elif inventory_items:
            manager_insights.append("All inventory items are above reorder thresholds.")

        machines = list(ERPMachine.objects.all())
        maint_count = sum(1 for m in machines if m.needs_maintenance)
        if maint_count:
            manager_insights.append(f"{maint_count} machine(s) require scheduled maintenance.")
        elif machines:
            manager_insights.append(f"All {len(machines)} machine(s) operating within maintenance limits.")

        if active_order:
            manager_insights.append(
                f"Active Order #{active_order.order_number} ({active_order.product_name}) is {active_order.completion_percentage}% complete."
            )
        if total_employees:
            manager_insights.append(f"Today's workforce attendance is {attendance_pct}% ({present_today}/{total_employees}).")

        # 8. Live Module Record Counts (replaces static Advanced Features)
        module_summary = [
            {'slug': 'production', 'icon': 'factory', 'label': 'Production', 'count': ERPProductionOrder.objects.count()},
            {'slug': 'inventory', 'icon': 'boxes', 'label': 'Inventory', 'count': len(inventory_items)},
            {'slug': 'purchase', 'icon': 'cart', 'label': 'Purchases', 'count': ERPPurchaseOrder.objects.count()},
            {'slug': 'sales', 'icon': 'tag', 'label': 'Sales Orders', 'count': ERPSalesOrder.objects.count()},
            {'slug': 'quality', 'icon': 'shield', 'label': 'QC Checks', 'count': ERPQualityInspection.objects.count()},
            {'slug': 'maintenance', 'icon': 'wrench', 'label': 'Machines', 'count': len(machines)},
            {'slug': 'finance', 'icon': 'wallet', 'label': 'Finance Logs', 'count': ERPFinancialRecord.objects.count()},
            {'slug': 'hr', 'icon': 'users', 'label': 'Employees', 'count': total_employees},
        ]

        chart_data = {
            'production': _build_production_series('month'),
            'inventory': {
                'labels': ['Raw Material', 'In Process', 'Finished Goods'],
                'values': inv_split,
            },
            'sales': {
                'labels': month_names,
                'current': sales_curr,
                'previous': sales_prev,
            },
            'finance': {
                'month': _net_sparkline(fin_month_records),
                'quarter': _net_sparkline(fin_quarter_records),
            },
        }

        cached_erp = {
            'kpis': {
                'total_production': f"{total_produced:,} pcs",
                'production_growth': _calc_growth(curr_month_prod, prev_month_prod),
                'total_sales': f"₹ {total_sales_lakhs} L",
                'sales_growth': _calc_growth(curr_month_sales, prev_month_sales),
                'inventory_value': f"₹ {inventory_lakhs} L",
                'inventory_count': len(inventory_items),
                'pending_orders': pending_orders,
                'orders_growth': _calc_growth(curr_month_orders, prev_month_orders),
            },
            'tracker': tracker,
            'alerts': alerts,
            'inventory_split': {
                'has_data': inventory_value_raw > 0,
                'total_lakhs': f"₹ {inventory_lakhs} L",
                'raw': inv_split[0],
                'wip': inv_split[1],
                'finished': inv_split[2],
            },
            'finance': {
                'revenue': f"₹ {int(revenue):,}",
                'expenses': f"₹ {int(expenses):,}",
                'profit': f"₹ {int(profit):,}",
                'revenue_growth': _calc_growth(curr_rev, prev_rev),
                'expenses_growth': _calc_growth(curr_exp, prev_exp),
                'profit_growth': _calc_growth(curr_rev - curr_exp, prev_rev - prev_exp),
            },
            'hr': {
                'total_employees': total_employees,
                'present_today': present_today,
                'attendance_pct': attendance_pct,
            },
            'manager_insights': manager_insights,
            'module_summary': module_summary,
            'chart_data': chart_data,
        }

        cache.set('erp_dashboard_data', cached_erp, 86400)

    context = {**cached_erp, **_get_erp_shell_context(request)}
    return render(request, 'erp/erp_dashboard.html', context)


ERP_PRODUCTION_STAGE_META = {
    'RAW_MATERIAL': ('muted', 1),
    'FORGING': ('cyan', 2),
    'HEAT_TREATMENT': ('amber', 3),
    'QUALITY_CHECK': ('purple', 4),
    'READY_DISPATCH': ('green', 5),
}


def _build_production_module_context():
    orders = list(ERPProductionOrder.objects.all().order_by('-id')[:50])
    module_rows = []
    stage_filter_map = {}

    total_target = 0
    total_produced = 0
    ready_count = 0
    active_count = 0

    for o in orders:
        target = o.target_quantity or 0
        produced = o.produced_quantity or 0
        pct = o.completion_percentage or 0

        status_key = str(o.current_stage or 'RAW_MATERIAL').upper()
        status_label = o.get_current_stage_display()
        tone, _ = ERP_PRODUCTION_STAGE_META.get(status_key, ('cyan', 99))

        total_target += target
        total_produced += produced
        if o.is_completed or status_key == 'READY_DISPATCH':
            ready_count += 1
        else:
            active_count += 1

        stage_filter_map[status_key] = status_label

        module_rows.append({
            'code': o.order_number,
            'title': o.product_name,
            'subtitle': (
                f"Raw {o.raw_material_pct}% · Forge {o.forging_pct}% · "
                f"Heat {o.heat_treatment_pct}% · QC {o.quality_check_pct}%"
            ),
            'metrics': [
                {'label': 'Target Qty', 'value': f"{target:,} pcs"},
                {'label': 'Produced', 'value': f"{produced:,} pcs"},
            ],
            'progress': pct,
            'status_key': status_key,
            'status_label': status_label,
            'status_tone': tone,
            'date': getattr(o, 'updated_at', None) or o.start_date,
        })

    avg_pct = round((total_produced / total_target) * 100) if total_target else 0

    status_filters = sorted(
        stage_filter_map.items(),
        key=lambda item: ERP_PRODUCTION_STAGE_META.get(item[0], ('cyan', 99))[1],
    )

    return {
        'module_columns': ['Order / Item', 'Target Qty', 'Produced', 'Progress', 'Stage', 'Date'],
        'module_rows': module_rows,
        'module_stats': [
            {'label': 'Total Orders', 'value': len(module_rows), 'tone': 'cyan'},
            {'label': 'In Production', 'value': active_count, 'tone': 'amber'},
            {'label': 'Ready to Dispatch', 'value': ready_count, 'tone': 'green'},
            {'label': 'Overall Output', 'value': f"{avg_pct}%", 'tone': 'purple'},
        ],
        'status_filters': status_filters,
    }


@never_cache
def erp_production_view(request):
    context = {
        **_get_erp_shell_context(request),
        'active_module': 'production',
        'module_title': 'Production Planning & Job Work',
        **_build_production_module_context(),
    }
    return render(request, 'erp/erp_production.html', context)

ERP_INVENTORY_CATEGORY_META = {
    'RAW': ('Raw Material', 'cyan', 1),
    'WIP': ('In Process (WIP)', 'purple', 2),
    'FINISHED': ('Finished Goods', 'amber', 3),
}


def _build_inventory_module_context():
    items = list(ERPInventoryItem.objects.all().order_by('category', 'id'))
    total_value_raw = sum((Decimal(item.total_value or 0) for item in items), Decimal('0'))
    total_value_float = float(total_value_raw)
    total_lakhs = round(total_value_float / 100000, 2)

    raw_val = sum((Decimal(i.total_value or 0) for i in items if i.category == 'RAW'), Decimal('0'))
    wip_val = sum((Decimal(i.total_value or 0) for i in items if i.category == 'WIP'), Decimal('0'))
    fin_val = sum((Decimal(i.total_value or 0) for i in items if i.category == 'FINISHED'), Decimal('0'))

    if total_value_float > 0:
        raw_pct = round(float(raw_val) / total_value_float * 100)
        wip_pct = round(float(wip_val) / total_value_float * 100)
        fin_pct = max(0, 100 - raw_pct - wip_pct)
    else:
        raw_pct = wip_pct = fin_pct = 0

    category_counts = {'RAW': 0, 'WIP': 0, 'FINISHED': 0}
    inventory_rows = []
    low_stock_count = 0
    out_of_stock_count = 0

    for item in items:
        cat_key = str(getattr(item, 'category', 'RAW') or 'RAW').upper()
        default_label, cat_tone, _ = ERP_INVENTORY_CATEGORY_META.get(cat_key, (cat_key, 'cyan', 99))
        cat_label = item.get_category_display() if hasattr(item, 'get_category_display') else default_label
        category_counts[cat_key] = category_counts.get(cat_key, 0) + 1

        sku = (
            getattr(item, 'sku', None)
            or getattr(item, 'item_code', None)
            or f"INV-{item.id:03d}"
        )
        name = getattr(item, 'name', None) or getattr(item, 'item_name', None) or str(item)
        unit = getattr(item, 'unit', '') or ''
        qty = float(getattr(item, 'quantity', getattr(item, 'current_stock', 0)) or 0)
        reorder = float(getattr(item, 'reorder_level', getattr(item, 'min_stock', 0)) or 0)
        item_val = float(getattr(item, 'total_value', 0) or 0)
        unit_price = float(getattr(item, 'unit_price', getattr(item, 'cost_per_unit', 0)) or 0)
        if unit_price == 0 and qty > 0 and item_val > 0:
            unit_price = item_val / qty

        is_low = bool(getattr(item, 'is_low_stock', False))
        if qty <= 0:
            out_of_stock_count += 1
            low_stock_count += 1
            status_label, status_tone = 'Out of Stock', 'red'
            health_pct = 0
        elif is_low:
            low_stock_count += 1
            status_label, status_tone = 'Low Stock', 'amber'
            health_pct = min(48, max(12, round((qty / reorder) * 50))) if reorder > 0 else 30
        else:
            status_label, status_tone = 'In Stock', 'green'
            health_pct = min(100, max(55, round((qty / (reorder * 2)) * 100))) if reorder > 0 else 100

        share_pct = round((item_val / total_value_float) * 100, 1) if total_value_float > 0 else 0
        qty_str = f"{qty:,.2f}".rstrip('0').rstrip('.')
        reorder_str = f"{reorder:,.2f}".rstrip('0').rstrip('.') if reorder > 0 else ''
        location = (
            getattr(item, 'warehouse', None)
            or getattr(item, 'location', None)
            or getattr(item, 'storage_bin', None)
            or 'Main Store'
        )
        updated = (
            getattr(item, 'updated_at', None)
            or getattr(item, 'last_updated', None)
            or getattr(item, 'created_at', None)
        )

        inventory_rows.append({
            'sku': sku,
            'name': name,
            'category_key': cat_key,
            'category_label': cat_label,
            'category_tone': cat_tone,
            'qty_num': qty,
            'qty_display': f"{qty_str} {unit}".strip(),
            'reorder_display': f"{reorder_str} {unit}".strip() if reorder_str else '',
            'unit_rate_display': f"₹ {unit_price:,.2f}" if unit_price else '—',
            'value_num': item_val,
            'value_display': f"₹ {item_val:,.0f}" if item_val else '₹ 0',
            'value_share_pct': share_pct,
            'health_pct': health_pct,
            'is_low_stock': is_low or qty <= 0,
            'status_label': status_label,
            'status_tone': status_tone,
            'location': location,
            'updated': updated,
        })

    healthy_count = max(0, len(inventory_rows) - low_stock_count)

    category_filters = [
        {'key': key, 'label': meta[0], 'count': category_counts.get(key, 0)}
        for key, meta in sorted(ERP_INVENTORY_CATEGORY_META.items(), key=lambda x: x[1][2])
        if category_counts.get(key, 0) > 0
    ]

    return {
        'inventory_rows': inventory_rows,
        'low_stock_count': low_stock_count,
        'category_filters': category_filters,
        'category_split': {
            'has_data': total_value_float > 0,
            'raw_pct': raw_pct,
            'wip_pct': wip_pct,
            'finished_pct': fin_pct,
        },
        'inventory_stats': [
            {'label': 'Total SKUs', 'value': len(inventory_rows), 'meta': f"{len(category_filters)} active categories", 'tone': 'cyan'},
            {'label': 'Total Valuation', 'value': f"₹ {total_lakhs} L", 'meta': f"₹ {int(total_value_raw):,} total", 'tone': 'purple'},
            {'label': 'Low Stock Alerts', 'value': low_stock_count, 'meta': f"{out_of_stock_count} out of stock", 'tone': 'red' if low_stock_count else 'green'},
            {'label': 'Healthy Stock', 'value': healthy_count, 'meta': 'Above reorder level', 'tone': 'green'},
        ],
    }


@never_cache
def erp_inventory_view(request):
    context = {
        **_get_erp_shell_context(request),
        'active_module': 'inventory',
        'module_title': 'Raw Material & Inventory Management',
        **_build_inventory_module_context(),
    }
    return render(request, 'erp/erp_inventory.html', context)

ERP_PURCHASE_STATUS_META = {
    'PENDING': ('Pending', 'amber', 1, 1),
    'ORDERED': ('Ordered', 'cyan', 1, 2),
    'IN_TRANSIT': ('In Transit', 'purple', 2, 3),
    'APPROVED': ('Approved', 'cyan', 1, 4),
    'RECEIVED': ('Received', 'green', 3, 5),
    'COMPLETED': ('Completed', 'green', 3, 6),
    'CANCELLED': ('Cancelled', 'red', 0, 7),
}


def _build_purchase_module_context():
    today = timezone.localdate()
    qs = ERPPurchaseOrder.objects.all()
    if hasattr(ERPPurchaseOrder, 'vendor'):
        qs = qs.select_related('vendor')
    orders = list(qs.order_by('-id'))
    vendors = list(ERPVendor.objects.all().order_by('id'))

    purchase_rows = []
    status_counts = {}
    status_labels = {}
    vendor_stats = {}
    vendor_names_set = set()

    total_spend = Decimal('0')
    open_spend = Decimal('0')
    open_count = 0
    received_count = 0
    overdue_count = 0

    for po in orders:
        po_number = (
            getattr(po, 'po_number', None)
            or getattr(po, 'order_number', None)
            or f"PO-{po.id:03d}"
        )

        vendor_obj = getattr(po, 'vendor', None)
        if vendor_obj is not None:
            vendor_name = (
                getattr(vendor_obj, 'name', None)
                or getattr(vendor_obj, 'company_name', None)
                or str(vendor_obj)
            )
            vendor_contact = getattr(vendor_obj, 'contact_person', '') or ''
            vendor_phone = getattr(vendor_obj, 'phone', '') or getattr(vendor_obj, 'contact_phone', '') or ''
            vendor_email = getattr(vendor_obj, 'email', '') or ''
        else:
            vendor_name = getattr(po, 'vendor_name', None) or 'Unassigned Supplier'
            vendor_contact = ''
            vendor_phone = ''
            vendor_email = ''

        vendor_names_set.add(vendor_name)

        item_obj = (
            getattr(po, 'inventory_item', None)
            or getattr(po, 'item', None)
            or getattr(po, 'material', None)
        )
        item_name = (
            getattr(item_obj, 'name', None)
            or (str(item_obj) if item_obj else None)
            or getattr(po, 'item_name', None)
            or getattr(po, 'material_name', None)
            or getattr(po, 'description', None)
            or 'General Procurement'
        )

        qty = getattr(po, 'quantity', None)
        unit = getattr(po, 'unit', None) or (getattr(item_obj, 'unit', '') if item_obj else '')
        if qty is not None:
            qty_str = f"{float(qty):,.2f}".rstrip('0').rstrip('.')
            qty_display = f"{qty_str} {unit}".strip()
        else:
            qty_display = ''

        amount_raw = Decimal(getattr(po, 'total_amount', getattr(po, 'amount', 0)) or 0)
        amount_num = float(amount_raw)
        total_spend += amount_raw

        status_key = str(getattr(po, 'status', 'ORDERED') or 'ORDERED').upper()
        default_label, tone, stage_step, _ = ERP_PURCHASE_STATUS_META.get(
            status_key, (status_key.replace('_', ' ').title(), 'cyan', 1, 99)
        )
        status_label = po.get_status_display() if hasattr(po, 'get_status_display') else default_label

        is_received = status_key in ('RECEIVED', 'COMPLETED')
        is_cancelled = status_key == 'CANCELLED'
        if is_received:
            received_count += 1
        elif not is_cancelled:
            open_count += 1
            open_spend += amount_raw

        order_date = getattr(po, 'order_date', None) or getattr(po, 'created_at', None)
        delivery_date = (
            getattr(po, 'expected_delivery_date', None)
            or getattr(po, 'expected_delivery', None)
            or getattr(po, 'delivery_date', None)
        )

        order_date_only = order_date.date() if hasattr(order_date, 'date') else order_date
        delivery_date_only = delivery_date.date() if hasattr(delivery_date, 'date') else delivery_date

        is_overdue = bool(
            delivery_date_only and not is_received and not is_cancelled and delivery_date_only < today
        )
        if is_overdue:
            overdue_count += 1

        status_counts[status_key] = status_counts.get(status_key, 0) + 1
        status_labels[status_key] = status_label

        vs = vendor_stats.setdefault(vendor_name, {'orders': 0, 'open': 0, 'spend': Decimal('0')})
        vs['orders'] += 1
        if not is_received and not is_cancelled:
            vs['open'] += 1
        vs['spend'] += amount_raw

        purchase_rows.append({
            'po_number': po_number,
            'vendor_name': vendor_name,
            'vendor_contact': vendor_contact,
            'vendor_phone': vendor_phone,
            'vendor_email': vendor_email,
            'item_name': item_name,
            'qty_display': qty_display,
            'amount_num': amount_num,
            'amount_display': f"₹ {amount_num:,.0f}" if amount_num else '₹ 0',
            'order_date_iso': order_date_only.isoformat() if order_date_only else '',
            'order_date_display': order_date_only.strftime('%d %b %Y') if order_date_only else '—',
            'delivery_date_display': delivery_date_only.strftime('%d %b %Y') if delivery_date_only else 'TBD',
            'is_overdue': is_overdue,
            'status_key': status_key,
            'status_label': status_label,
            'status_tone': tone,
            'stage_step': stage_step,
            'notes': getattr(po, 'notes', '') or getattr(po, 'remarks', '') or '',
        })

    # Build Vendor Directory Cards
    vendor_cards = []
    seen_vendor_names = set()
    for v in vendors:
        vname = getattr(v, 'name', None) or getattr(v, 'company_name', None) or str(v)
        seen_vendor_names.add(vname)
        st = vendor_stats.get(vname, {'orders': 0, 'open': 0, 'spend': Decimal('0')})
        spend_val = float(st['spend'])
        spend_lakhs = round(spend_val / 100000, 2)
        spend_display = f"₹ {spend_lakhs} L" if spend_val >= 100000 else f"₹ {int(spend_val):,}"
        is_active = getattr(v, 'is_active', True)

        vendor_cards.append({
            'name': vname,
            'initial': vname[:1].upper() if vname else 'V',
            'contact_person': getattr(v, 'contact_person', '') or '',
            'phone': getattr(v, 'phone', '') or getattr(v, 'contact_phone', '') or '',
            'email': getattr(v, 'email', '') or '',
            'location': getattr(v, 'city', '') or getattr(v, 'address', '') or '',
            'rating': getattr(v, 'rating', None),
            'order_count': st['orders'],
            'open_count': st['open'],
            'total_spend_display': spend_display,
            'status_label': 'Active' if is_active else 'Inactive',
            'status_tone': 'green' if is_active else 'muted',
        })

    # Include any vendor names referenced on POs if ERPVendor table had extras/missing entries
    for vname in sorted(vendor_names_set - seen_vendor_names):
        st = vendor_stats[vname]
        spend_val = float(st['spend'])
        spend_lakhs = round(spend_val / 100000, 2)
        vendor_cards.append({
            'name': vname,
            'initial': vname[:1].upper(),
            'contact_person': '',
            'phone': '',
            'email': '',
            'location': '',
            'rating': None,
            'order_count': st['orders'],
            'open_count': st['open'],
            'total_spend_display': f"₹ {spend_lakhs} L" if spend_val >= 100000 else f"₹ {int(spend_val):,}",
            'status_label': 'Active',
            'status_tone': 'green',
        })

    total_orders = len(purchase_rows)
    fulfillment_pct = round((received_count / total_orders) * 100) if total_orders else 0
    total_spend_lakhs = round(float(total_spend) / 100000, 2)
    open_spend_lakhs = round(float(open_spend) / 100000, 2)

    sorted_status_keys = sorted(
        status_counts.keys(),
        key=lambda k: ERP_PURCHASE_STATUS_META.get(k, ('', 'cyan', 1, 99))[3],
    )

    status_filters = [
        {'key': k, 'label': status_labels[k], 'count': status_counts[k]}
        for k in sorted_status_keys
    ]

    mix_segments = []
    if total_orders > 0:
        for k in sorted_status_keys:
            tone = ERP_PURCHASE_STATUS_META.get(k, ('', 'cyan', 1, 99))[1]
            mix_segments.append({
                'key': k,
                'label': status_labels[k],
                'tone': tone,
                'pct': round((status_counts[k] / total_orders) * 100),
            })

    return {
        'purchase_rows': purchase_rows,
        'vendor_cards': vendor_cards,
        'vendor_filter_options': sorted(vendor_names_set),
        'status_filters': status_filters,
        'status_mix': {
            'has_data': total_orders > 0,
            'segments': mix_segments,
        },
        'purchase_stats': [
            {
                'label': 'Total Purchase Orders',
                'value': total_orders,
                'meta': f"{received_count} received · {fulfillment_pct}% fulfilled",
                'tone': 'cyan',
            },
            {
                'label': 'Procurement Spend',
                'value': f"₹ {total_spend_lakhs} L" if float(total_spend) >= 100000 else f"₹ {int(total_spend):,}",
                'meta': f"₹ {int(total_spend):,} total",
                'tone': 'purple',
            },
            {
                'label': 'Open Orders',
                'value': open_count,
                'meta': f"{overdue_count} overdue" if overdue_count else f"₹ {open_spend_lakhs} L pipeline",
                'tone': 'red' if overdue_count else 'amber',
            },
            {
                'label': 'Active Vendors',
                'value': len(vendor_cards),
                'meta': 'Verified suppliers',
                'tone': 'green',
            },
        ],
    }


@never_cache
def erp_purchase_view(request):
    context = {
        **_get_erp_shell_context(request),
        'active_module': 'purchase',
        'module_title': 'Purchase & Vendor Management',
        **_build_purchase_module_context(),
    }
    return render(request, 'erp/erp_purchase.html', context)

ERP_SALES_STATUS_META = {
    'PENDING': ('Pending', 'amber', 1, 1),
    'CONFIRMED': ('Confirmed', 'cyan', 1, 2),
    'IN_PRODUCTION': ('In Production', 'purple', 2, 3),
    'READY_DISPATCH': ('Ready to Dispatch', 'cyan', 2, 4),
    'DISPATCHED': ('Dispatched', 'cyan', 3, 5),
    'DELIVERED': ('Delivered', 'green', 4, 6),
    'COMPLETED': ('Delivered', 'green', 4, 7),
    'CANCELLED': ('Cancelled', 'red', 0, 8),
}


def _build_sales_module_context():
    today = timezone.localdate()
    orders = list(ERPSalesOrder.objects.all().order_by('-id'))

    total_revenue_raw = sum(
        (Decimal(getattr(o, 'total_amount', getattr(o, 'amount', 0)) or 0) for o in orders),
        Decimal('0'),
    )
    total_revenue_float = float(total_revenue_raw)

    sales_rows = []
    status_counts = {}
    status_labels = {}
    customer_stats = {}

    delivered_count = 0
    dispatched_count = 0
    pending_count = 0
    overdue_count = 0
    pipeline_value = Decimal('0')

    for so in orders:
        order_number = (
            getattr(so, 'order_number', None)
            or getattr(so, 'so_number', None)
            or f"SO-{so.id:04d}"
        )

        customer_obj = getattr(so, 'customer', None)
        if customer_obj is not None:
            customer_name = (
                getattr(customer_obj, 'name', None)
                or getattr(customer_obj, 'company_name', None)
                or str(customer_obj)
            )
        else:
            customer_name = (
                getattr(so, 'customer_name', None)
                or getattr(so, 'client_name', None)
                or 'Walk-in / Direct Client'
            )

        item_obj = (
            getattr(so, 'inventory_item', None)
            or getattr(so, 'product', None)
            or getattr(so, 'item', None)
        )
        product_name = (
            getattr(so, 'product_name', None)
            or getattr(item_obj, 'name', None)
            or (str(item_obj) if item_obj else None)
            or getattr(so, 'description', None)
            or 'Forged Components Batch'
        )

        qty = getattr(so, 'quantity', None)
        unit = getattr(so, 'unit', None) or (getattr(item_obj, 'unit', '') if item_obj else 'pcs')
        if qty is not None:
            qty_str = f"{float(qty):,.2f}".rstrip('0').rstrip('.')
            qty_display = f"{qty_str} {unit}".strip()
        else:
            qty_display = ''

        amount_raw = Decimal(getattr(so, 'total_amount', getattr(so, 'amount', 0)) or 0)
        amount_num = float(amount_raw)
        share_pct = round((amount_num / total_revenue_float) * 100, 1) if total_revenue_float > 0 else 0

        status_key = str(getattr(so, 'status', 'PENDING') or 'PENDING').upper()
        default_label, tone, stage_step, _ = ERP_SALES_STATUS_META.get(
            status_key, (status_key.replace('_', ' ').title(), 'cyan', 1, 99)
        )
        status_label = so.get_status_display() if hasattr(so, 'get_status_display') else default_label

        is_delivered = status_key in ('DELIVERED', 'COMPLETED')
        is_dispatched = status_key == 'DISPATCHED'
        is_cancelled = status_key == 'CANCELLED'

        if is_delivered:
            delivered_count += 1
        elif is_dispatched:
            dispatched_count += 1
            pipeline_value += amount_raw
        elif not is_cancelled:
            pending_count += 1
            pipeline_value += amount_raw

        order_date = getattr(so, 'order_date', None) or getattr(so, 'created_at', None)
        dispatch_date = (
            getattr(so, 'dispatch_date', None)
            or getattr(so, 'delivery_date', None)
            or getattr(so, 'expected_delivery_date', None)
        )

        order_date_only = order_date.date() if hasattr(order_date, 'date') else order_date
        dispatch_date_only = dispatch_date.date() if hasattr(dispatch_date, 'date') else dispatch_date

        is_overdue = bool(
            dispatch_date_only and not is_delivered and not is_cancelled and dispatch_date_only < today
        )
        if is_overdue:
            overdue_count += 1

        status_counts[status_key] = status_counts.get(status_key, 0) + 1
        status_labels[status_key] = status_label

        cs = customer_stats.setdefault(customer_name, {
            'orders': 0,
            'active': 0,
            'delivered': 0,
            'revenue': Decimal('0'),
            'last_date': None,
        })
        cs['orders'] += 1
        if is_delivered:
            cs['delivered'] += 1
        elif not is_cancelled:
            cs['active'] += 1
        cs['revenue'] += amount_raw
        if order_date_only and (cs['last_date'] is None or order_date_only > cs['last_date']):
            cs['last_date'] = order_date_only

        destination = (
            getattr(so, 'shipping_address', None)
            or getattr(so, 'delivery_address', None)
            or getattr(so, 'destination', None)
            or getattr(so, 'city', None)
            or ''
        )
        tracking_ref = (
            getattr(so, 'tracking_number', None)
            or getattr(so, 'lr_number', None)
            or getattr(so, 'vehicle_number', None)
            or ''
        )

        sales_rows.append({
            'order_number': order_number,
            'customer_name': customer_name,
            'product_name': product_name,
            'qty_display': qty_display,
            'amount_num': amount_num,
            'amount_display': f"₹ {amount_num:,.0f}" if amount_num else '₹ 0',
            'revenue_share_pct': share_pct,
            'order_date_iso': order_date_only.isoformat() if order_date_only else '',
            'order_date_display': order_date_only.strftime('%d %b %Y') if order_date_only else '—',
            'dispatch_date_display': dispatch_date_only.strftime('%d %b %Y') if dispatch_date_only else ('Delivered' if is_delivered else 'Scheduled'),
            'is_overdue': is_overdue,
            'status_key': status_key,
            'status_label': status_label,
            'status_tone': tone,
            'stage_step': stage_step,
            'destination': destination,
            'tracking_ref': tracking_ref,
            'notes': getattr(so, 'notes', '') or getattr(so, 'remarks', '') or '',
        })

    # Build Customer Cards sorted by highest revenue
    customer_cards = []
    for cname, st in sorted(customer_stats.items(), key=lambda x: x[1]['revenue'], reverse=True):
        rev_val = float(st['revenue'])
        rev_lakhs = round(rev_val / 100000, 2)
        rev_display = f"₹ {rev_lakhs} L" if rev_val >= 100000 else f"₹ {int(rev_val):,}"
        fulfillment_pct = round((st['delivered'] / st['orders']) * 100) if st['orders'] else 0
        rev_share = round((rev_val / total_revenue_float) * 100, 1) if total_revenue_float > 0 else 0

        customer_cards.append({
            'name': cname,
            'initial': cname[:1].upper() if cname else 'C',
            'order_count': st['orders'],
            'active_count': st['active'],
            'total_revenue_display': rev_display,
            'fulfillment_pct': fulfillment_pct,
            'revenue_share_pct': rev_share,
            'last_order_display': st['last_date'].strftime('%d %b %Y') if st['last_date'] else '—',
            'status_label': 'Active' if st['active'] > 0 else 'Fulfilled',
            'status_tone': 'cyan' if st['active'] > 0 else 'green',
        })

    total_orders = len(sales_rows)
    fulfillment_pct = round((delivered_count / total_orders) * 100) if total_orders else 0
    total_rev_lakhs = round(total_revenue_float / 100000, 2)
    pipeline_lakhs = round(float(pipeline_value) / 100000, 2)

    sorted_status_keys = sorted(
        status_counts.keys(),
        key=lambda k: ERP_SALES_STATUS_META.get(k, ('', 'cyan', 1, 99))[3],
    )

    status_filters = [
        {'key': k, 'label': status_labels[k], 'count': status_counts[k]}
        for k in sorted_status_keys
    ]

    mix_segments = []
    if total_orders > 0:
        for k in sorted_status_keys:
            tone = ERP_SALES_STATUS_META.get(k, ('', 'cyan', 1, 99))[1]
            mix_segments.append({
                'key': k,
                'label': status_labels[k],
                'tone': tone,
                'pct': round((status_counts[k] / total_orders) * 100),
            })

    return {
        'sales_rows': sales_rows,
        'customer_cards': customer_cards,
        'customer_filter_options': sorted(customer_stats.keys()),
        'status_filters': status_filters,
        'status_mix': {
            'has_data': total_orders > 0,
            'segments': mix_segments,
        },
        'sales_stats': [
            {
                'label': 'Total Sales Orders',
                'value': total_orders,
                'meta': f"{delivered_count} delivered · {fulfillment_pct}% fulfilled",
                'tone': 'cyan',
            },
            {
                'label': 'Total Revenue',
                'value': f"₹ {total_rev_lakhs} L" if total_revenue_float >= 100000 else f"₹ {int(total_revenue_raw):,}",
                'meta': f"₹ {int(total_revenue_raw):,} booked",
                'tone': 'green',
            },
            {
                'label': 'Pending & In Transit',
                'value': pending_count + dispatched_count,
                'meta': f"{overdue_count} delayed" if overdue_count else f"{dispatched_count} dispatched · ₹ {pipeline_lakhs} L",
                'tone': 'red' if overdue_count else 'amber',
            },
            {
                'label': 'Active Customers',
                'value': len(customer_cards),
                'meta': f"{pending_count} orders awaiting dispatch",
                'tone': 'purple',
            },
        ],
    }


@never_cache
def erp_sales_view(request):
    context = {
        **_get_erp_shell_context(request),
        'active_module': 'sales',
        'module_title': 'Sales & Dispatch',
        **_build_sales_module_context(),
    }
    return render(request, 'erp/erp_sales.html', context)

ERP_QC_STATUS_META = {
    'PASSED': ('Passed', 'green', 3, 1),
    'APPROVED': ('Passed', 'green', 3, 2),
    'PENDING': ('Pending', 'amber', 2, 3),
    'IN_PROGRESS': ('Inspecting', 'cyan', 2, 4),
    'REWORK': ('Rework', 'purple', 2, 5),
    'FAILED': ('Failed', 'red', 3, 6),
    'REJECTED': ('Failed', 'red', 3, 7),
}


def _build_quality_module_context():
    qs = ERPQualityInspection.objects.all()
    if hasattr(ERPQualityInspection, 'production_order'):
        qs = qs.select_related('production_order')
    inspections = list(qs.order_by('-id'))

    qc_rows = []
    status_counts = {}
    status_labels = {}
    inspector_stats = {}

    passed_count = 0
    pending_count = 0
    failed_count = 0
    total_defects = 0

    for qc in inspections:
        prod_order = getattr(qc, 'production_order', None)
        order_ref = (
            getattr(prod_order, 'order_number', None)
            or getattr(qc, 'order_number', None)
            or getattr(qc, 'batch_number', None)
            or f"PRD-{qc.id:03d}"
        )
        qc_code = (
            getattr(qc, 'inspection_code', None)
            or getattr(qc, 'qc_number', None)
            or f"QC {order_ref}"
        )
        product_name = (
            getattr(prod_order, 'product_name', None)
            or getattr(prod_order, 'item_name', None)
            or getattr(qc, 'product_name', None)
            or getattr(qc, 'item_name', None)
            or f"Batch {order_ref}"
        )

        insp_obj = (
            getattr(qc, 'inspector', None)
            or getattr(qc, 'inspected_by', None)
            or getattr(qc, 'checked_by', None)
        )
        if insp_obj is not None and not isinstance(insp_obj, str):
            inspector_name = (
                (insp_obj.get_full_name().strip() if hasattr(insp_obj, 'get_full_name') else '')
                or getattr(insp_obj, 'name', None)
                or getattr(insp_obj, 'username', None)
                or str(insp_obj)
            )
        else:
            inspector_name = (
                getattr(qc, 'inspector_name', None)
                or (insp_obj if isinstance(insp_obj, str) and insp_obj.strip() else None)
                or 'QA Lab Team'
            )

        status_raw = (
            getattr(qc, 'status', None)
            or getattr(qc, 'result', None)
            or 'PENDING'
        )
        status_key = str(status_raw).upper()
        default_label, tone, stage_step, _ = ERP_QC_STATUS_META.get(
            status_key, (status_key.replace('_', ' ').title(), 'cyan', 2, 99)
        )
        if hasattr(qc, 'get_status_display'):
            status_label = qc.get_status_display()
        elif hasattr(qc, 'get_result_display'):
            status_label = qc.get_result_display()
        else:
            status_label = default_label

        is_passed = status_key in ('PASSED', 'APPROVED')
        is_failed = status_key in ('FAILED', 'REJECTED')
        is_pending = status_key in ('PENDING', 'IN_PROGRESS')

        if is_passed:
            passed_count += 1
        elif is_failed:
            failed_count += 1
        else:
            pending_count += 1

        defects_val = int(
            getattr(qc, 'defects_found', None)
            or getattr(qc, 'defect_count', None)
            or getattr(qc, 'rejected_quantity', None)
            or getattr(qc, 'failed_quantity', None)
            or 0
        )
        total_defects += defects_val

        sample_qty = (
            getattr(qc, 'inspected_quantity', None)
            or getattr(qc, 'sample_size', None)
            or getattr(qc, 'checked_quantity', None)
            or getattr(prod_order, 'completed_quantity', None)
            or getattr(prod_order, 'target_quantity', None)
            or getattr(prod_order, 'quantity', None)
        )
        unit = getattr(prod_order, 'unit', '') if prod_order else ''
        if sample_qty:
            sample_str = f"{float(sample_qty):,.2f}".rstrip('0').rstrip('.')
            sample_display = f"{sample_str} {unit or 'pcs'}".strip()
        else:
            sample_display = ''

        explicit_yield = getattr(qc, 'pass_rate', None) or getattr(qc, 'quality_score', None)
        if explicit_yield is not None:
            yield_pct = max(0, min(100, round(float(explicit_yield))))
            yield_display = f"{yield_pct}%"
        elif is_pending:
            yield_pct = 50
            yield_display = 'Awaiting QC'
        elif sample_qty and float(sample_qty) > 0:
            yield_pct = max(0, min(100, round(((float(sample_qty) - defects_val) / float(sample_qty)) * 100)))
            yield_display = f"{yield_pct}%"
        elif is_passed:
            yield_pct = 100
            yield_display = '100%'
        elif is_failed:
            yield_pct = 35
            yield_display = 'Failed'
        else:
            yield_pct = 65
            yield_display = 'Rework'

        insp_date = (
            getattr(qc, 'inspection_date', None)
            or getattr(qc, 'inspected_at', None)
            or getattr(qc, 'updated_at', None)
            or getattr(qc, 'created_at', None)
        )
        date_only = insp_date.date() if hasattr(insp_date, 'date') else insp_date

        stage_label = (
            getattr(qc, 'inspection_type', None)
            or getattr(qc, 'stage', None)
            or (prod_order.get_current_stage_display() if prod_order and hasattr(prod_order, 'get_current_stage_display') else None)
            or 'Final Inspection'
        )
        notes = (
            getattr(qc, 'notes', None)
            or getattr(qc, 'remarks', None)
            or getattr(qc, 'defect_details', None)
            or getattr(qc, 'comments', None)
            or ''
        )

        status_counts[status_key] = status_counts.get(status_key, 0) + 1
        status_labels[status_key] = status_label

        ist = inspector_stats.setdefault(inspector_name, {
            'total': 0,
            'passed': 0,
            'failed': 0,
            'pending': 0,
            'defects': 0,
            'last_date': None,
        })
        ist['total'] += 1
        if is_passed:
            ist['passed'] += 1
        elif is_failed:
            ist['failed'] += 1
        else:
            ist['pending'] += 1
        ist['defects'] += defects_val
        if date_only and (ist['last_date'] is None or date_only > ist['last_date']):
            ist['last_date'] = date_only

        qc_rows.append({
            'qc_code': qc_code,
            'order_ref': order_ref,
            'product_name': product_name,
            'inspector_name': inspector_name,
            'stage_label': stage_label,
            'sample_display': sample_display,
            'defects_num': defects_val,
            'defects_display': f"{defects_val} defect{'s' if defects_val != 1 else ''}" if defects_val > 0 else '0 defects',
            'yield_pct': yield_pct,
            'yield_display': yield_display,
            'date_iso': date_only.isoformat() if date_only else '',
            'date_display': date_only.strftime('%d %b %Y') if date_only else ('Pending' if is_pending else '—'),
            'status_key': status_key,
            'status_label': status_label,
            'status_tone': tone,
            'stage_step': stage_step,
            'is_failed': is_failed,
            'notes': notes,
        })

    inspector_cards = []
    for iname, st in sorted(inspector_stats.items(), key=lambda x: x[1]['total'], reverse=True):
        completed = st['passed'] + st['failed']
        pass_rate = round((st['passed'] / completed) * 100) if completed > 0 else 0
        inspector_cards.append({
            'name': iname,
            'initial': iname[:1].upper() if iname else 'Q',
            'total_count': st['total'],
            'passed_count': st['passed'],
            'failed_count': st['failed'],
            'defects_total': st['defects'],
            'pass_rate': pass_rate,
            'last_audit_display': st['last_date'].strftime('%d %b %Y') if st['last_date'] else '—',
            'status_label': 'Pending Queue' if st['pending'] > 0 else 'Up to Date',
            'status_tone': 'amber' if st['pending'] > 0 else 'green',
        })

    total_records = len(qc_rows)
    completed_total = passed_count + failed_count
    pass_rate_overall = round((passed_count / completed_total) * 100) if completed_total > 0 else 0

    sorted_status_keys = sorted(
        status_counts.keys(),
        key=lambda k: ERP_QC_STATUS_META.get(k, ('', 'cyan', 2, 99))[3],
    )

    status_filters = [
        {'key': k, 'label': status_labels[k], 'count': status_counts[k]}
        for k in sorted_status_keys
    ]

    mix_segments = []
    if total_records > 0:
        for k in sorted_status_keys:
            tone = ERP_QC_STATUS_META.get(k, ('', 'cyan', 2, 99))[1]
            mix_segments.append({
                'key': k,
                'label': status_labels[k],
                'tone': tone,
                'pct': round((status_counts[k] / total_records) * 100),
            })

    return {
        'qc_rows': qc_rows,
        'inspector_cards': inspector_cards,
        'inspector_filter_options': sorted(inspector_stats.keys()),
        'status_filters': status_filters,
        'status_mix': {
            'has_data': total_records > 0,
            'segments': mix_segments,
        },
        'qc_stats': [
            {
                'label': 'Total Inspections',
                'value': total_records,
                'meta': f"{completed_total} completed · {pending_count} open",
                'tone': 'cyan',
            },
            {
                'label': 'QA Pass Rate',
                'value': f"{pass_rate_overall}%",
                'meta': f"{passed_count} passed of {completed_total} audited",
                'tone': 'green' if pass_rate_overall >= 75 else 'amber',
            },
            {
                'label': 'Pending QC',
                'value': pending_count,
                'meta': 'Awaiting lab sign-off',
                'tone': 'amber',
            },
            {
                'label': 'Failed / Rejected',
                'value': failed_count,
                'meta': f"{total_defects} total defects logged",
                'tone': 'red' if failed_count else 'green',
            },
        ],
    }


@never_cache
def erp_quality_view(request):
    context = {
        **_get_erp_shell_context(request),
        'active_module': 'quality',
        'module_title': 'Quality Control (QC)',
        **_build_quality_module_context(),
    }
    return render(request, 'erp/erp_quality.html', context)

ERP_MACHINE_STATUS_META = {
    'RUNNING': ('Running', 'green', 4, 1),
    'OPERATIONAL': ('Running', 'green', 4, 1),
    'IDLE': ('Idle', 'cyan', 3, 2),
    'STANDBY': ('Idle', 'cyan', 3, 2),
    'MAINTENANCE': ('Maintenance', 'amber', 2, 3),
    'UNDER_MAINTENANCE': ('Maintenance', 'amber', 2, 3),
    'DOWN': ('Down', 'red', 1, 4),
    'BREAKDOWN': ('Down', 'red', 1, 4),
    'OFFLINE': ('Down', 'red', 1, 4),
}

ERP_MACHINE_ZONE_PREFIXES = {
    'FP': 'Forging Press Bay',
    'IF': 'Induction Heating',
    'HT': 'Heat Treatment',
    'CNC': 'CNC Machining',
    'SH': 'Surface Finishing',
    'SB': 'Surface Finishing',
    'DH': 'Forging Hammer Bay',
    'HM': 'Forging Hammer Bay',
}


def _infer_machine_zone(machine, code, name):
    explicit = (
        getattr(machine, 'department', None)
        or getattr(machine, 'location', None)
        or getattr(machine, 'bay', None)
        or getattr(machine, 'zone', None)
        or getattr(machine, 'section', None)
        or getattr(machine, 'machine_type', None)
    )
    if explicit:
        return str(explicit).strip()

    parts = str(code).upper().split('-')
    if len(parts) >= 2 and parts[1] in ERP_MACHINE_ZONE_PREFIXES:
        return ERP_MACHINE_ZONE_PREFIXES[parts[1]]

    lower_name = str(name).lower()
    if 'forging' in lower_name or 'press' in lower_name or 'hammer' in lower_name:
        return 'Forging Bay'
    if 'induction' in lower_name or 'heater' in lower_name or 'furnace' in lower_name or 'heat' in lower_name:
        return 'Heat Treatment'
    if 'cnc' in lower_name or 'lathe' in lower_name or 'machining' in lower_name:
        return 'CNC Machining'
    if 'blast' in lower_name or 'polish' in lower_name or 'grind' in lower_name:
        return 'Surface Finishing'
    return 'Production Floor'


def _build_maintenance_module_context():
    today = timezone.localdate()
    machines = list(ERPMachine.objects.all().order_by('id'))

    machine_rows = []
    status_counts = {}
    status_labels = {}
    zone_stats = {}

    running_count = 0
    idle_count = 0
    maint_count = 0
    down_count = 0
    due_alert_count = 0
    health_sum = 0

    for m in machines:
        code = (
            getattr(m, 'machine_code', None)
            or getattr(m, 'code', None)
            or getattr(m, 'asset_code', None)
            or f"MCH-{m.id:02d}"
        )
        name = getattr(m, 'name', None) or getattr(m, 'machine_name', None) or str(m)
        zone_name = _infer_machine_zone(m, code, name)

        raw_status = str(getattr(m, 'status', 'RUNNING') or 'RUNNING').upper()
        default_label, tone, priority, _ = ERP_MACHINE_STATUS_META.get(
            raw_status, (raw_status.replace('_', ' ').title(), 'cyan', 3, 99)
        )
        status_label = m.get_status_display() if hasattr(m, 'get_status_display') else default_label

        # Normalize status key for the 4-state indicator & filters
        if raw_status in ('RUNNING', 'OPERATIONAL'):
            status_key = 'RUNNING'
            running_count += 1
        elif raw_status in ('IDLE', 'STANDBY'):
            status_key = 'IDLE'
            idle_count += 1
        elif raw_status in ('MAINTENANCE', 'UNDER_MAINTENANCE'):
            status_key = 'MAINTENANCE'
            maint_count += 1
        elif raw_status in ('DOWN', 'BREAKDOWN', 'OFFLINE'):
            status_key = 'DOWN'
            down_count += 1
        else:
            status_key = raw_status

        explicit_health = (
            getattr(m, 'efficiency', None)
            or getattr(m, 'uptime_percentage', None)
            or getattr(m, 'uptime', None)
            or getattr(m, 'health_score', None)
        )
        if explicit_health is not None:
            health_pct = max(0, min(100, round(float(explicit_health))))
            health_display = f"{health_pct}%"
        else:
            fallback_health = {
                'RUNNING': (94, 'Optimal'),
                'IDLE': (80, 'Standby'),
                'MAINTENANCE': (45, 'Servicing'),
                'DOWN': (15, 'Critical'),
            }
            health_pct, health_display = fallback_health.get(status_key, (75, status_label))

        health_sum += health_pct

        hours = (
            getattr(m, 'operating_hours', None)
            or getattr(m, 'runtime_hours', None)
            or getattr(m, 'running_hours', None)
        )
        if hours is not None:
            hours_str = f"{float(hours):,.1f}".rstrip('0').rstrip('.')
            hours_display = f"{hours_str} hrs"
        else:
            hours_display = ''

        last_svc = (
            getattr(m, 'last_maintenance_date', None)
            or getattr(m, 'last_service_date', None)
            or getattr(m, 'last_serviced', None)
        )
        next_svc = (
            getattr(m, 'next_maintenance_date', None)
            or getattr(m, 'next_service_date', None)
            or getattr(m, 'scheduled_maintenance', None)
        )
        last_date = last_svc.date() if hasattr(last_svc, 'date') else last_svc
        next_date = next_svc.date() if hasattr(next_svc, 'date') else next_svc

        due_state = 'ok'
        if next_date:
            days_left = (next_date - today).days
            if days_left < 0:
                due_state = 'overdue'
                due_alert_count += 1
            elif days_left <= 7:
                due_state = 'soon'
                due_alert_count += 1

        tech_obj = (
            getattr(m, 'technician', None)
            or getattr(m, 'assigned_technician', None)
            or getattr(m, 'operator', None)
            or getattr(m, 'assigned_to', None)
        )
        if tech_obj is not None and not isinstance(tech_obj, str):
            technician = (
                (tech_obj.get_full_name().strip() if hasattr(tech_obj, 'get_full_name') else '')
                or getattr(tech_obj, 'name', None)
                or str(tech_obj)
            )
        else:
            technician = (tech_obj or '').strip() if isinstance(tech_obj, str) else ''

        notes = (
            getattr(m, 'maintenance_notes', None)
            or getattr(m, 'notes', None)
            or getattr(m, 'remarks', None)
            or getattr(m, 'description', None)
            or ''
        )
        updated = getattr(m, 'updated_at', None) or getattr(m, 'last_updated', None) or getattr(m, 'created_at', None)
        updated_date = updated.date() if hasattr(updated, 'date') else updated

        status_counts[status_key] = status_counts.get(status_key, 0) + 1
        status_labels[status_key] = status_label

        zs = zone_stats.setdefault(zone_name, {
            'total': 0,
            'running': 0,
            'alerts': 0,
            'down': 0,
            'health_total': 0,
            'next_date': None,
        })
        zs['total'] += 1
        if status_key == 'RUNNING':
            zs['running'] += 1
        if status_key in ('MAINTENANCE', 'DOWN') or due_state == 'overdue':
            zs['alerts'] += 1
        if status_key == 'DOWN':
            zs['down'] += 1
        zs['health_total'] += health_pct
        if next_date and (zs['next_date'] is None or next_date < zs['next_date']):
            zs['next_date'] = next_date

        machine_rows.append({
            'code': code,
            'name': name,
            'zone_name': zone_name,
            'status_key': status_key,
            'status_label': status_label,
            'status_tone': tone,
            'priority': priority,
            'is_down': status_key == 'DOWN',
            'is_maint': status_key == 'MAINTENANCE',
            'health_pct': health_pct,
            'health_display': health_display,
            'hours_display': hours_display,
            'technician': technician,
            'last_service_display': last_date.strftime('%d %b %Y') if last_date else '—',
            'next_service_iso': next_date.isoformat() if next_date else '',
            'next_service_display': next_date.strftime('%d %b %Y') if next_date else 'Scheduled',
            'due_state': due_state,
            'notes': notes,
            'updated_display': updated_date.strftime('%d %b %Y') if updated_date else '—',
        })

    # Build Shop Zone Cards sorted by alerts first, then machine count
    zone_cards = []
    for zname, st in sorted(zone_stats.items(), key=lambda x: (-x[1]['alerts'], -x[1]['total'], x[0])):
        avg_health = round(st['health_total'] / st['total']) if st['total'] else 0
        if st['down'] > 0:
            z_label, z_tone = 'Fault Alert', 'red'
        elif st['alerts'] > 0:
            z_label, z_tone = 'In Service', 'amber'
        elif st['running'] > 0:
            z_label, z_tone = 'Operational', 'green'
        else:
            z_label, z_tone = 'Standby', 'cyan'

        zone_cards.append({
            'name': zname,
            'initial': zname[:1].upper() if zname else 'Z',
            'sub_label': f"{st['running']} of {st['total']} active",
            'total_count': st['total'],
            'running_count': st['running'],
            'alert_count': st['alerts'],
            'avg_health': avg_health,
            'next_service_display': st['next_date'].strftime('%d %b %Y') if st['next_date'] else 'Routine',
            'status_label': z_label,
            'status_tone': z_tone,
        })

    total_machines = len(machine_rows)
    operational_count = running_count + idle_count
    availability_pct = round((operational_count / total_machines) * 100) if total_machines else 0
    avg_fleet_health = round(health_sum / total_machines) if total_machines else 0

    sorted_status_keys = sorted(
        status_counts.keys(),
        key=lambda k: ERP_MACHINE_STATUS_META.get(k, ('', 'cyan', 3, 99))[3],
    )

    status_filters = [
        {'key': k, 'label': status_labels[k], 'count': status_counts[k]}
        for k in sorted_status_keys
    ]

    mix_segments = []
    if total_machines > 0:
        for k in sorted_status_keys:
            tone = ERP_MACHINE_STATUS_META.get(k, ('', 'cyan', 3, 99))[1]
            mix_segments.append({
                'key': k,
                'label': status_labels[k],
                'tone': tone,
                'pct': round((status_counts[k] / total_machines) * 100),
            })

    return {
        'machine_rows': machine_rows,
        'zone_cards': zone_cards,
        'zone_filter_options': sorted(zone_stats.keys()),
        'status_filters': status_filters,
        'status_mix': {
            'has_data': total_machines > 0,
            'segments': mix_segments,
        },
        'maintenance_stats': [
            {
                'label': 'Total Machines',
                'value': total_machines,
                'meta': f"{running_count} running · {idle_count} idle",
                'tone': 'cyan',
            },
            {
                'label': 'Fleet Availability',
                'value': f"{availability_pct}%",
                'meta': f"{avg_fleet_health}% avg equipment health",
                'tone': 'green' if availability_pct >= 75 else 'amber',
            },
            {
                'label': 'In Maintenance',
                'value': maint_count,
                'meta': f"{due_alert_count} service due/overdue" if due_alert_count else 'Scheduled servicing',
                'tone': 'amber',
            },
            {
                'label': 'Breakdown / Down',
                'value': down_count,
                'meta': 'Immediate action needed' if down_count else 'All lines operational',
                'tone': 'red' if down_count else 'green',
            },
        ],
    }


@never_cache
def erp_maintenance_view(request):
    context = {
        **_get_erp_shell_context(request),
        'active_module': 'maintenance',
        'module_title': 'Machine & Maintenance Management',
        **_build_maintenance_module_context(),
    }
    return render(request, 'erp/erp_maintenance.html', context)

ERP_FINANCE_TYPE_META = {
    'REVENUE': ('Revenue', 'green', '+', 1),
    'INCOME': ('Revenue', 'green', '+', 1),
    'CREDIT': ('Revenue', 'green', '+', 1),
    'EXPENSE': ('Expense', 'red', '-', 2),
    'DEBIT': ('Expense', 'red', '-', 2),
    'PAYABLE': ('Payable', 'amber', '-', 3),
    'RECEIVABLE': ('Receivable', 'cyan', '+', 4),
}


def _format_inr_compact(amount):
    val = float(amount or 0)
    sign = '-' if val < 0 else ''
    abs_val = abs(val)
    if abs_val >= 10000000:
        return f"{sign}₹ {abs_val / 10000000:.2f} Cr"
    if abs_val >= 100000:
        return f"{sign}₹ {abs_val / 100000:.2f} L"
    return f"{sign}₹ {int(round(abs_val)):,}"


def _build_finance_module_context():
    records = list(ERPFinancialRecord.objects.all().order_by('-id'))

    revenue_total = Decimal('0')
    expense_total = Decimal('0')
    revenue_count = 0
    expense_count = 0
    parsed_items = []

    for rec in records:
        raw_type = str(
            getattr(rec, 'record_type', None)
            or getattr(rec, 'transaction_type', None)
            or getattr(rec, 'entry_type', None)
            or getattr(rec, 'type', None)
            or 'EXPENSE'
        ).upper()

        default_label, tone, sign, _ = ERP_FINANCE_TYPE_META.get(
            raw_type, (raw_type.replace('_', ' ').title(), 'cyan', '', 99)
        )
        if hasattr(rec, 'get_record_type_display'):
            type_label = rec.get_record_type_display()
        elif hasattr(rec, 'get_transaction_type_display'):
            type_label = rec.get_transaction_type_display()
        else:
            type_label = default_label

        # Normalize key so INCOME/CREDIT group cleanly with REVENUE, DEBIT with EXPENSE
        if raw_type in ('REVENUE', 'INCOME', 'CREDIT'):
            type_key = 'REVENUE'
        elif raw_type in ('EXPENSE', 'DEBIT'):
            type_key = 'EXPENSE'
        else:
            type_key = raw_type

        amount_raw = Decimal(getattr(rec, 'amount', 0) or 0)
        if type_key == 'REVENUE':
            revenue_total += amount_raw
            revenue_count += 1
        elif type_key == 'EXPENSE':
            expense_total += amount_raw
            expense_count += 1

        parsed_items.append((rec, type_key, type_label, tone, sign, amount_raw))

    revenue_float = float(revenue_total)
    expense_float = float(expense_total)
    gross_volume = revenue_float + expense_float
    max_single = max((float(x[5]) for x in parsed_items), default=0)

    finance_rows = []
    type_counts = {}
    type_labels = {}
    category_stats = {}

    for rec, type_key, type_label, tone, sign, amount_raw in parsed_items:
        amount_num = float(amount_raw)
        pool_total = revenue_float if type_key == 'REVENUE' else (expense_float if type_key == 'EXPENSE' else gross_volume)
        flow_share_pct = round((amount_num / pool_total) * 100, 1) if pool_total > 0 else 0
        bar_pct = max(8, round((amount_num / max_single) * 100)) if max_single > 0 else 0

        category = (
            getattr(rec, 'category', None)
            or getattr(rec, 'account_head', None)
            or getattr(rec, 'head', None)
            or 'General Ledger'
        )
        title = (
            getattr(rec, 'title', None)
            or getattr(rec, 'particulars', None)
            or category
        )
        notes = (
            getattr(rec, 'description', None)
            or getattr(rec, 'notes', None)
            or getattr(rec, 'remarks', None)
            or ''
        )
        if notes == title:
            notes = ''

        voucher_code = (
            getattr(rec, 'voucher_number', None)
            or getattr(rec, 'reference_number', None)
            or getattr(rec, 'invoice_number', None)
            or f"FIN-{rec.id:04d}"
        )

        rec_date = (
            getattr(rec, 'date', None)
            or getattr(rec, 'transaction_date', None)
            or getattr(rec, 'record_date', None)
            or getattr(rec, 'created_at', None)
        )
        date_only = rec_date.date() if hasattr(rec_date, 'date') else rec_date

        payment_mode = (
            getattr(rec, 'payment_mode', None)
            or getattr(rec, 'payment_method', None)
            or ('NEFT / RTGS' if amount_num >= 200000 else 'Bank Transfer')
        )
        record_status = (
            (rec.get_status_display() if hasattr(rec, 'get_status_display') else getattr(rec, 'status', None))
            or ('Settled' if type_key == 'REVENUE' else 'Booked')
        )

        type_counts[type_key] = type_counts.get(type_key, 0) + 1
        type_labels[type_key] = type_label

        cs = category_stats.setdefault(category, {
            'count': 0,
            'total': Decimal('0'),
            'rev': Decimal('0'),
            'exp': Decimal('0'),
            'last_date': None,
        })
        cs['count'] += 1
        cs['total'] += amount_raw
        if type_key == 'REVENUE':
            cs['rev'] += amount_raw
        else:
            cs['exp'] += amount_raw
        if date_only and (cs['last_date'] is None or date_only > cs['last_date']):
            cs['last_date'] = date_only

        finance_rows.append({
            'voucher_code': voucher_code,
            'title': title,
            'category': category,
            'type_key': type_key,
            'type_label': type_label,
            'type_tone': tone,
            'amount_num': amount_num,
            'amount_signed': f"{sign}₹ {amount_num:,.0f}",
            'amount_compact': _format_inr_compact(amount_num),
            'flow_share_pct': flow_share_pct,
            'bar_pct': bar_pct,
            'date_iso': date_only.isoformat() if date_only else '',
            'date_display': date_only.strftime('%d %b %Y') if date_only else '—',
            'payment_mode': payment_mode,
            'record_status': record_status,
            'notes': notes,
        })

    # Build Category Cards sorted by highest total value
    category_cards = []
    for cname, st in sorted(category_stats.items(), key=lambda x: x[1]['total'], reverse=True):
        is_rev = st['rev'] >= st['exp']
        cat_total_float = float(st['total'])
        pool = revenue_float if is_rev else expense_float
        share_pct = round((cat_total_float / pool) * 100, 1) if pool > 0 else 0
        avg_val = cat_total_float / st['count'] if st['count'] else 0

        category_cards.append({
            'name': cname,
            'initial': cname[:1].upper() if cname else 'F',
            'count': st['count'],
            'total_compact': _format_inr_compact(cat_total_float),
            'total_exact': f"₹ {cat_total_float:,.0f}",
            'avg_compact': _format_inr_compact(avg_val),
            'share_pct': share_pct,
            'type_label': 'Revenue' if is_rev else 'Expense',
            'tone': 'green' if is_rev else 'red',
            'last_date_display': st['last_date'].strftime('%d %b %Y') if st['last_date'] else '—',
        })

    net_profit = revenue_total - expense_total
    profit_margin = round((float(net_profit) / revenue_float) * 100, 1) if revenue_float > 0 else 0

    sorted_type_keys = sorted(
        type_counts.keys(),
        key=lambda k: ERP_FINANCE_TYPE_META.get(k, ('', 'cyan', '', 99))[3],
    )

    type_filters = [
        {'key': k, 'label': type_labels[k], 'count': type_counts[k]}
        for k in sorted_type_keys
    ]

    mix_segments = []
    if gross_volume > 0:
        if revenue_float > 0:
            mix_segments.append({
                'key': 'REVENUE',
                'label': 'Revenue',
                'tone': 'green',
                'pct': round((revenue_float / gross_volume) * 100),
            })
        if expense_float > 0:
            mix_segments.append({
                'key': 'EXPENSE',
                'label': 'Expense',
                'tone': 'red',
                'pct': round((expense_float / gross_volume) * 100),
            })

    return {
        'finance_rows': finance_rows,
        'category_cards': category_cards,
        'category_filter_options': sorted(category_stats.keys()),
        'type_filters': type_filters,
        'cashflow_mix': {
            'has_data': len(mix_segments) > 0,
            'segments': mix_segments,
        },
        'finance_stats': [
            {
                'label': 'Total Revenue',
                'value': _format_inr_compact(revenue_total),
                'meta': f"{revenue_count} credit entries booked",
                'tone': 'green',
            },
            {
                'label': 'Total Expenses',
                'value': _format_inr_compact(expense_total),
                'meta': f"{expense_count} operating debits",
                'tone': 'red',
            },
            {
                'label': 'Net Cashflow',
                'value': _format_inr_compact(net_profit),
                'meta': f"{profit_margin}% operating margin",
                'tone': 'cyan' if net_profit >= 0 else 'red',
            },
            {
                'label': 'Account Heads',
                'value': len(category_cards),
                'meta': f"{len(finance_rows)} total vouchers logged",
                'tone': 'purple',
            },
        ],
    }


@never_cache
def erp_finance_view(request):
    context = {
        **_get_erp_shell_context(request),
        'active_module': 'finance',
        'module_title': 'Finance & Accounts',
        **_build_finance_module_context(),
    }
    return render(request, 'erp/erp_finance.html', context)

ERP_HR_STATUS_META = {
    'ACTIVE': ('Active', 'green', 1),
    'PRESENT': ('Active', 'green', 1),
    'ON_SHIFT': ('On Shift', 'green', 1),
    'ON_LEAVE': ('On Leave', 'amber', 2),
    'LEAVE': ('On Leave', 'amber', 2),
    'PROBATION': ('Probation', 'purple', 3),
    'INACTIVE': ('Inactive', 'red', 4),
    'TERMINATED': ('Inactive', 'red', 4),
}

ERP_HR_DEPT_TONES = {
    'production': 'cyan',
    'forging': 'amber',
    'quality control': 'green',
    'maintenance': 'purple',
    'inventory': 'cyan',
    'hr & admin': 'purple',
    'finance': 'green',
    'sales': 'amber',
}


def _build_hr_module_context():
    employees = list(ERPEmployee.objects.all().order_by('id'))

    parsed = []
    total_payroll = Decimal('0')
    active_count = 0
    leave_count = 0
    attendance_sum = 0
    salary_values = []

    for emp in employees:
        emp_code = (
            getattr(emp, 'employee_id', None)
            or getattr(emp, 'emp_code', None)
            or getattr(emp, 'code', None)
            or f"EMP-{1000 + emp.id}"
        )

        full_name = (
            getattr(emp, 'full_name', None)
            or getattr(emp, 'name', None)
            or f"{getattr(emp, 'first_name', '')} {getattr(emp, 'last_name', '')}".strip()
            or str(emp)
        )

        department = (
            (emp.get_department_display() if hasattr(emp, 'get_department_display') else getattr(emp, 'department', None))
            or 'Operations'
        )
        department = str(department).strip()

        designation = (
            getattr(emp, 'designation', None)
            or getattr(emp, 'role', None)
            or getattr(emp, 'job_title', None)
            or getattr(emp, 'position', None)
            or f"{department} Specialist"
        )

        salary_raw = (
            getattr(emp, 'monthly_salary', None)
            or getattr(emp, 'salary', None)
            or getattr(emp, 'base_salary', None)
            or getattr(emp, 'basic_salary', None)
            or 0
        )
        salary_dec = Decimal(salary_raw or 0)
        salary_num = float(salary_dec)
        total_payroll += salary_dec
        if salary_num > 0:
            salary_values.append(salary_num)

        raw_status = getattr(emp, 'status', None) or getattr(emp, 'employment_status', None)
        if raw_status:
            status_raw_key = str(raw_status).upper().replace(' ', '_')
        else:
            is_active_flag = getattr(emp, 'is_active', True)
            status_raw_key = 'ACTIVE' if is_active_flag else 'INACTIVE'

        default_label, status_tone, _ = ERP_HR_STATUS_META.get(
            status_raw_key, (status_raw_key.replace('_', ' ').title(), 'cyan', 99)
        )
        if hasattr(emp, 'get_status_display'):
            status_label = emp.get_status_display()
        elif hasattr(emp, 'get_employment_status_display'):
            status_label = emp.get_employment_status_display()
        else:
            status_label = default_label

        if status_raw_key in ('ACTIVE', 'PRESENT', 'ON_SHIFT'):
            status_key = 'ACTIVE'
            active_count += 1
        elif status_raw_key in ('ON_LEAVE', 'LEAVE'):
            status_key = 'ON_LEAVE'
            leave_count += 1
        elif status_raw_key in ('INACTIVE', 'TERMINATED'):
            status_key = 'INACTIVE'
        else:
            status_key = status_raw_key

        att_raw = (
            getattr(emp, 'attendance_percentage', None)
            or getattr(emp, 'attendance_rate', None)
            or getattr(emp, 'attendance', None)
        )
        if att_raw is not None:
            att_pct = max(0, min(100, round(float(att_raw))))
        else:
            att_pct = 96 if status_key == 'ACTIVE' else (72 if status_key == 'ON_LEAVE' else 0)
        attendance_sum += att_pct

        shift_label = (
            (emp.get_shift_display() if hasattr(emp, 'get_shift_display') else getattr(emp, 'shift', None))
            or 'Day Shift'
        )

        joined = (
            getattr(emp, 'joining_date', None)
            or getattr(emp, 'date_joined', None)
            or getattr(emp, 'hire_date', None)
            or getattr(emp, 'created_at', None)
        )
        joined_date = joined.date() if hasattr(joined, 'date') else joined

        phone = getattr(emp, 'phone', None) or getattr(emp, 'phone_number', None) or getattr(emp, 'mobile', None) or ''
        email = getattr(emp, 'email', None) or ''
        notes = getattr(emp, 'notes', None) or getattr(emp, 'remarks', None) or ''

        parsed.append({
            'emp_code': emp_code,
            'full_name': full_name,
            'department': department,
            'designation': designation,
            'salary_dec': salary_dec,
            'salary_num': salary_num,
            'status_key': status_key,
            'status_label': status_label,
            'status_tone': status_tone,
            'att_pct': att_pct,
            'shift_label': str(shift_label),
            'joined_date': joined_date,
            'phone': str(phone).strip(),
            'email': str(email).strip(),
            'notes': str(notes).strip(),
        })

    total_payroll_float = float(total_payroll)
    max_salary = max(salary_values, default=0)
    fallback_tones = ['cyan', 'amber', 'green', 'purple']

    hr_rows = []
    dept_stats = {}
    status_seen = {}

    for idx, p in enumerate(parsed):
        dept = p['department']
        dept_tone = ERP_HR_DEPT_TONES.get(dept.lower(), fallback_tones[idx % len(fallback_tones)])
        has_salary = p['salary_num'] > 0
        payroll_share = round((p['salary_num'] / total_payroll_float) * 100, 1) if total_payroll_float > 0 else 0

        att_pct = p['att_pct']
        if att_pct >= 90:
            att_tone, att_label = 'green', 'Excellent'
        elif att_pct >= 75:
            att_tone, att_label = 'amber', 'Regular'
        else:
            att_tone, att_label = 'red', 'Low'

        bar_pct = max(10, round((p['salary_num'] / max_salary) * 100)) if max_salary > 0 else att_pct
        bar_tone = dept_tone if has_salary else att_tone

        status_seen[p['status_key']] = p['status_label']

        ds = dept_stats.setdefault(dept, {
            'total': 0,
            'active': 0,
            'payroll': Decimal('0'),
            'att_sum': 0,
            'tone': dept_tone,
        })
        ds['total'] += 1
        if p['status_key'] == 'ACTIVE':
            ds['active'] += 1
        ds['payroll'] += p['salary_dec']
        ds['att_sum'] += att_pct

        hr_rows.append({
            'emp_code': p['emp_code'],
            'full_name': p['full_name'],
            'initial': p['full_name'][:1].upper() if p['full_name'] else 'E',
            'designation': p['designation'],
            'department': dept,
            'dept_tone': dept_tone,
            'status_key': p['status_key'],
            'status_label': p['status_label'],
            'status_tone': p['status_tone'],
            'has_salary': has_salary,
            'salary_num': p['salary_num'],
            'salary_display': f"₹ {p['salary_num']:,.0f}" if has_salary else 'On File',
            'annual_display': _format_inr_compact(p['salary_num'] * 12) if has_salary else '',
            'payroll_share_pct': payroll_share,
            'bar_pct': bar_pct,
            'bar_tone': bar_tone,
            'attendance_pct': att_pct,
            'attendance_tone': att_tone,
            'attendance_label': att_label,
            'shift_label': p['shift_label'],
            'joined_display': p['joined_date'].strftime('%d %b %Y') if p['joined_date'] else '—',
            'phone': p['phone'],
            'email': p['email'],
            'notes': p['notes'],
        })

    total_staff = len(hr_rows)
    avg_attendance = round(attendance_sum / total_staff) if total_staff else 0
    avg_salary = (total_payroll_float / total_staff) if total_staff else 0

    sorted_depts = sorted(dept_stats.items(), key=lambda x: (-x[1]['total'], -float(x[1]['payroll']), x[0]))

    dept_filters = [
        {'key': dname, 'label': dname, 'count': st['total']}
        for dname, st in sorted_depts
    ]

    dept_cards = []
    mix_segments = []
    for dname, st in sorted_depts:
        dept_pay = float(st['payroll'])
        dept_avg_pay = dept_pay / st['total'] if st['total'] else 0
        headcount_pct = round((st['total'] / total_staff) * 100) if total_staff else 0
        pay_share_pct = round((dept_pay / total_payroll_float) * 100, 1) if total_payroll_float > 0 else 0
        dept_avg_att = round(st['att_sum'] / st['total']) if st['total'] else 0

        dept_cards.append({
            'name': dname,
            'initial': dname[:1].upper() if dname else 'D',
            'tone': st['tone'],
            'total_count': st['total'],
            'active_count': st['active'],
            'headcount_pct': headcount_pct,
            'payroll_compact': _format_inr_compact(dept_pay) if dept_pay > 0 else '—',
            'avg_pay_compact': _format_inr_compact(dept_avg_pay) if dept_avg_pay > 0 else '—',
            'payroll_share_pct': pay_share_pct,
            'avg_attendance': dept_avg_att,
        })

        if total_staff > 0:
            mix_segments.append({
                'key': dname,
                'label': dname,
                'tone': st['tone'],
                'pct': headcount_pct,
            })

    status_filter_options = [
        {'key': k, 'label': status_seen[k]}
        for k in sorted(status_seen.keys(), key=lambda k: ERP_HR_STATUS_META.get(k, ('', 'cyan', 99))[2])
    ]

    return {
        'hr_rows': hr_rows,
        'dept_cards': dept_cards,
        'dept_filters': dept_filters,
        'status_filter_options': status_filter_options,
        'dept_mix': {
            'has_data': len(mix_segments) > 0,
            'segments': mix_segments,
        },
        'hr_stats': [
            {
                'label': 'Total Workforce',
                'value': total_staff,
                'meta': f"{active_count} active · {leave_count} on leave",
                'tone': 'cyan',
            },
            {
                'label': 'Monthly Payroll',
                'value': _format_inr_compact(total_payroll) if total_payroll_float > 0 else 'Configured',
                'meta': f"Avg {_format_inr_compact(avg_salary)} / employee" if avg_salary > 0 else f"{total_staff} staff on roll",
                'tone': 'green',
            },
            {
                'label': 'Avg Attendance',
                'value': f"{avg_attendance}%",
                'meta': 'Monthly shop-floor score',
                'tone': 'green' if avg_attendance >= 90 else 'amber',
            },
            {
                'label': 'Departments',
                'value': len(dept_cards),
                'meta': f"{sorted_depts[0][0]} largest ({sorted_depts[0][1]['total']})" if sorted_depts else 'No units yet',
                'tone': 'purple',
            },
        ],
    }


@never_cache
def erp_hr_view(request):
    context = {
        **_get_erp_shell_context(request),
        'active_module': 'hr',
        'module_title': 'HR & Payroll',
        **_build_hr_module_context(),
    }
    return render(request, 'erp/erp_hr.html', context)

@never_cache
def erp_module_view(request, module_slug):
    dedicated_views = {
        'production': erp_production_view,
        'inventory': erp_inventory_view,
        'purchase': erp_purchase_view,
        'sales': erp_sales_view,
        'quality': erp_quality_view,
        'maintenance': erp_maintenance_view,
        'finance': erp_finance_view,
        'hr': erp_hr_view,
    }

    view_func = dedicated_views.get(module_slug, erp_inventory_view)
    return view_func(request)


def erp_analytics_api(request):
    period = request.GET.get('period', 'month')
    return JsonResponse(_build_production_series(period))
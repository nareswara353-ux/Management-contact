import openpyxl
from openpyxl.styles import Font, Alignment
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.utils import timezone
from datetime import timedelta
from .models import Contact, Tag
from .forms import ContactForm


def get_active_contacts():
    """Return queryset of contacts that are not soft-deleted."""
    return Contact.objects.filter(is_deleted=False)


# ============= SEMUA VIEW HARUS LOGIN =============
@login_required
def contact_list(request):
    query = request.GET.get('q', '')
    tag_id = request.GET.get('tag', '')
    view_style = request.GET.get('view', 'grid')

    contacts = get_active_contacts()
    if query:
        contacts = contacts.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(phone__icontains=query) |
            Q(email__icontains=query)
        )
    if tag_id:
        contacts = contacts.filter(tags__id=tag_id)

    paginator = Paginator(contacts, 12)
    page = request.GET.get('page')
    try:
        contacts_page = paginator.page(page)
    except PageNotAnInteger:
        contacts_page = paginator.page(1)
    except EmptyPage:
        contacts_page = paginator.page(paginator.num_pages)

    tags = Tag.objects.all()
    return render(request, 'contacts/list.html', {
        'contacts': contacts_page,
        'tags': tags,
        'query': query,
        'selected_tag': tag_id,
        'view_style': view_style,
    })


@login_required
def contact_detail(request, pk):
    contact = get_object_or_404(Contact, pk=pk, is_deleted=False)
    return render(request, 'contacts/detail.html', {'contact': contact})


@login_required
def contact_create(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.owner = request.user
            contact.save()
            form.save_m2m()
            messages.success(request, 'Kontak berhasil ditambahkan.')
            return redirect('contacts:contact_list')
    else:
        form = ContactForm()
    return render(request, 'contacts/form.html', {'form': form, 'title': 'Tambah Kontak'})


@login_required
def contact_update(request, pk):
    contact = get_object_or_404(Contact, pk=pk, is_deleted=False)
    if request.method == 'POST':
        form = ContactForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            messages.success(request, 'Kontak berhasil diperbarui.')
            return redirect('contacts:contact_list')
    else:
        form = ContactForm(instance=contact)
    return render(request, 'contacts/form.html', {'form': form, 'title': 'Edit Kontak'})


@login_required
def contact_delete(request, pk):
    contact = get_object_or_404(Contact, pk=pk, is_deleted=False)
    if request.method == 'POST':
        contact.delete()
        messages.success(request, 'Kontak dipindahkan ke tempat sampah.')
        return redirect('contacts:contact_list')
    return render(request, 'contacts/delete.html', {'contact': contact})


@login_required
def trash_list(request):
    contacts = Contact.objects.filter(is_deleted=True)
    return render(request, 'contacts/trash.html', {'contacts': contacts})


@login_required
def restore_contact(request, pk):
    contact = get_object_or_404(Contact, pk=pk, is_deleted=True)
    contact.restore()
    messages.success(request, 'Kontak berhasil dipulihkan.')
    return redirect('contacts:trash_list')


@login_required
def hard_delete_contact(request, pk):
    contact = get_object_or_404(Contact, pk=pk, is_deleted=True)
    if request.method == 'POST':
        contact.hard_delete()
        messages.success(request, 'Kontak dihapus permanen.')
        return redirect('contacts:trash_list')
    return render(request, 'contacts/hard_delete.html', {'contact': contact})


@login_required
def export_contacts(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Kontak"

    headers = ['ID', 'Nama Depan', 'Nama Belakang', 'Telepon', 'Email', 'Alamat',
               'Tags', 'Favorit', 'Tanggal Lahir', 'Catatan', 'Dibuat']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')

    query = request.GET.get('q', '')
    tag_id = request.GET.get('tag', '')
    contacts = get_active_contacts()
    if query:
        contacts = contacts.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(phone__icontains=query) |
            Q(email__icontains=query)
        )
    if tag_id:
        contacts = contacts.filter(tags__id=tag_id)

    for row, contact in enumerate(contacts, 2):
        ws.cell(row=row, column=1, value=contact.id)
        ws.cell(row=row, column=2, value=contact.first_name)
        ws.cell(row=row, column=3, value=contact.last_name)
        ws.cell(row=row, column=4, value=contact.phone)
        ws.cell(row=row, column=5, value=contact.email)
        ws.cell(row=row, column=6, value=contact.address)
        ws.cell(row=row, column=7, value=", ".join([t.name for t in contact.tags.all()]))
        ws.cell(row=row, column=8, value="Ya" if contact.is_favorite else "Tidak")
        ws.cell(row=row, column=9, value=contact.birth_date.strftime('%Y-%m-%d') if contact.birth_date else '')
        ws.cell(row=row, column=10, value=contact.notes)
        ws.cell(row=row, column=11, value=contact.created_at.strftime('%Y-%m-%d %H:%M'))

    # Auto-adjust column widths
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        ws.column_dimensions[column].width = min(max_length + 2, 40)

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="kontak.xlsx"'
    wb.save(response)
    return response


@login_required
def import_contacts(request):
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        wb = openpyxl.load_workbook(file)
        ws = wb.active
        created_count = 0
        for row in ws.iter_rows(min_row=2, values_only=True):
            first_name, last_name, phone, email, address, tags_str, favorite, birth_date_str, notes = row
            if not first_name:
                continue
            if Contact.objects.filter(phone=phone, is_deleted=False).exists():
                continue
            contact = Contact(
                first_name=first_name,
                last_name=last_name or '',
                phone=phone,
                email=email or '',
                address=address or '',
                notes=notes or '',
                is_favorite=(favorite and favorite.lower() == 'ya'),
                birth_date=birth_date_str if birth_date_str else None,
            )
            contact.save()
            if tags_str:
                tag_names = [t.strip() for t in tags_str.split(',') if t.strip()]
                for tn in tag_names:
                    tag, _ = Tag.objects.get_or_create(name=tn)
                    contact.tags.add(tag)
            created_count += 1
        messages.success(request, f'Berhasil import {created_count} kontak.')
        return redirect('contacts:contact_list')
    return render(request, 'contacts/import.html')


@login_required
def download_vcard(request, pk):
    contact = get_object_or_404(Contact, pk=pk, is_deleted=False)
    vcard = f"""BEGIN:VCARD
VERSION:3.0
FN:{contact.full_name}
N:{contact.last_name};{contact.first_name};;;
TEL:{contact.phone}
EMAIL:{contact.email}
ADR:{contact.address}
NOTE:{contact.notes}
END:VCARD"""
    response = HttpResponse(vcard, content_type='text/vcard')
    response['Content-Disposition'] = f'attachment; filename="{contact.full_name}.vcf"'
    return response


@login_required
def send_email(request, pk):
    contact = get_object_or_404(Contact, pk=pk, is_deleted=False)
    subject = f"Pesan untuk {contact.full_name}"
    body = f"Halo {contact.full_name},"
    mailto_url = f"mailto:{contact.email}?subject={subject}&body={body}"
    return redirect(mailto_url)


@login_required
def bulk_action(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        ids = request.POST.getlist('selected_ids')
        if not ids:
            messages.warning(request, 'Pilih minimal satu kontak.')
            return redirect('contacts:contact_list')

        if action == 'delete':
            contacts = Contact.objects.filter(id__in=ids, is_deleted=False)
            for c in contacts:
                c.delete()
            messages.success(request, f'{len(ids)} kontak dipindahkan ke tempat sampah.')
            return redirect('contacts:contact_list')

        elif action == 'restore':
            contacts = Contact.objects.filter(id__in=ids, is_deleted=True)
            for c in contacts:
                c.restore()
            messages.success(request, f'{len(ids)} kontak dipulihkan.')
            return redirect('contacts:trash_list')

        elif action == 'hard_delete':
            contacts = Contact.objects.filter(id__in=ids, is_deleted=True)
            count = contacts.count()
            contacts.delete()
            messages.success(request, f'{count} kontak dihapus permanen.')
            return redirect('contacts:trash_list')

        elif action.startswith('add_tag_'):
            tag_id = action.split('_')[-1]
            tag = get_object_or_404(Tag, id=tag_id)
            contacts = Contact.objects.filter(id__in=ids, is_deleted=False)
            for c in contacts:
                c.tags.add(tag)
            messages.success(request, f'Tag "{tag.name}" ditambahkan ke {len(ids)} kontak.')
            return redirect('contacts:contact_list')

        elif action.startswith('remove_tag_'):
            tag_id = action.split('_')[-1]
            tag = get_object_or_404(Tag, id=tag_id)
            contacts = Contact.objects.filter(id__in=ids, is_deleted=False)
            for c in contacts:
                c.tags.remove(tag)
            messages.success(request, f'Tag "{tag.name}" dihapus dari {len(ids)} kontak.')
            return redirect('contacts:contact_list')

        messages.error(request, 'Aksi tidak valid.')
        return redirect('contacts:contact_list')

    return redirect('contacts:contact_list')


@login_required
def dashboard(request):
    total_contacts = get_active_contacts().count()
    favorite_count = get_active_contacts().filter(is_favorite=True).count()

    tag_counts = Tag.objects.annotate(count=Count('contact')).filter(count__gt=0)
    tag_data = [{'name': tag.name, 'count': tag.count} for tag in tag_counts]

    now = timezone.now()
    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    new_this_month = get_active_contacts().filter(created_at__gte=start_of_month).count()

    today = timezone.now().date()
    next_week = today + timedelta(days=7)
    upcoming_birthdays = get_active_contacts().filter(
        birth_date__isnull=False
    ).filter(
        Q(
            birth_date__month__gte=today.month,
            birth_date__day__gte=today.day,
            birth_date__month__lte=next_week.month,
            birth_date__day__lte=next_week.day,
        ) |
        Q(
            birth_date__month=today.month,
            birth_date__day=today.day,
        )
    ).distinct()

    context = {
        'total_contacts': total_contacts,
        'favorite_count': favorite_count,
        'tag_counts': tag_counts,
        'tag_data': tag_data,
        'new_this_month': new_this_month,
        'upcoming_birthdays': upcoming_birthdays[:10],
    }
    return render(request, 'contacts/dashboard.html', context)


@login_required
def upcoming_birthdays_api(request):
    today = timezone.now().date()
    next_week = today + timedelta(days=7)
    birthdays = get_active_contacts().filter(
        birth_date__isnull=False,
        birth_date__month__gte=today.month,
        birth_date__day__gte=today.day,
        birth_date__month__lte=next_week.month,
        birth_date__day__lte=next_week.day,
    ).distinct()
    data = [{'id': c.id, 'name': c.full_name, 'birth_date': c.birth_date.strftime('%Y-%m-%d')} for c in birthdays]
    return JsonResponse(data, safe=False)


@login_required
def merge_contacts(request):
    if request.method == 'POST':
        primary_id = request.POST.get('primary')
        duplicate_ids = request.POST.getlist('duplicates')
        if not primary_id or not duplicate_ids:
            messages.error(request, 'Pilih kontak utama dan duplikat.')
            return redirect('contacts:contact_list')

        primary = get_object_or_404(Contact, pk=primary_id, is_deleted=False)
        duplicates = Contact.objects.filter(id__in=duplicate_ids, is_deleted=False).exclude(pk=primary_id)

        for dup in duplicates:
            if not primary.phone and dup.phone:
                primary.phone = dup.phone
            if not primary.email and dup.email:
                primary.email = dup.email
            if not primary.address and dup.address:
                primary.address = dup.address
            if not primary.notes and dup.notes:
                primary.notes = dup.notes
            for tag in dup.tags.all():
                primary.tags.add(tag)
            dup.delete()

        primary.save()
        messages.success(request, f'Berhasil menggabungkan {len(duplicates)} kontak duplikat.')
        return redirect('contacts:contact_list')

    duplicates = Contact.objects.filter(is_deleted=False).values('phone').annotate(count=Count('id')).filter(count__gt=1)
    duplicate_groups = []
    for item in duplicates:
        contacts = Contact.objects.filter(phone=item['phone'], is_deleted=False)
        duplicate_groups.append(contacts)

    return render(request, 'contacts/merge.html', {'duplicate_groups': duplicate_groups})

    
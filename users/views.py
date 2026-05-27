from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib.auth import views as auth_views
from .models import User, Skill
from .forms import UserRegistrationForm, UserEditForm
from django.contrib.auth import authenticate, login as auth_login


def user_list(request):
    """Список пользователей с фильтрацией по навыкам"""
    users = User.objects.all()
    
    # Фильтрация по навыкам
    skill_filter = request.GET.get('skill')
    if skill_filter:
        users = users.filter(skills__name=skill_filter)
    
    # Сортировка по дате регистрации (новые сверху)
    users = users.order_by('-date_joined')
    
    # Пагинация (12 пользователей на страницу)
    paginator = Paginator(users, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Все навыки для фильтра
    all_skills = Skill.objects.all().order_by('name')
    
    return render(request, 'users/user_list.html', {
        'page_obj': page_obj,
        'all_skills': all_skills,
        'selected_skill': skill_filter,
    })

def user_detail(request, pk):
    """Детальная страница пользователя"""
    user = get_object_or_404(User, pk=pk)
    return render(request, 'users/user-details.html', {
        'user': user,
    })

def register(request):
    """Регистрация пользователя"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            # ИСПРАВЛЕНО: прямой путь вместо 'login'
            return redirect('/users/login/')
    else:
        form = UserRegistrationForm()
    return render(request, 'users/register.html', {'form': form})

@login_required
def edit_profile(request):
    """Редактирование профиля"""
    if request.method == 'POST':
        form = UserEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            # ИСПРАВЛЕНО: прямой путь вместо 'user_detail'
            return redirect(f'/users/{request.user.pk}/')
    else:
        form = UserEditForm(instance=request.user)
    return render(request, 'users/edit_profile.html', {'form': form})


@login_required
def add_skill(request):
    """Добавление навыка (AJAX)"""
    if request.method == 'POST':
        skill_name = request.POST.get('skill_name', '').strip()
        if skill_name:
            skill, created = Skill.objects.get_or_create(name=skill_name)
            request.user.skills.add(skill)
            return JsonResponse({
                'status': 'ok',
                'skill_id': skill.id,
                'skill_name': skill.name
            })
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def remove_skill(request):
    """Удаление навыка (AJAX)"""
    if request.method == 'POST':
        skill_id = request.POST.get('skill_id')
        try:
            skill = Skill.objects.get(id=skill_id)
            request.user.skills.remove(skill)
            return JsonResponse({'status': 'ok'})
        except Skill.DoesNotExist:
            return JsonResponse({'status': 'error'}, status=404)
    return JsonResponse({'status': 'error'}, status=400)

def skill_autocomplete(request):
    """Автодополнение для навыков"""
    term = request.GET.get('term', '')
    if term:
        skills = Skill.objects.filter(name__icontains=term)[:10]
        results = [{'label': skill.name, 'value': skill.name} for skill in skills]
        return JsonResponse(results, safe=False)
    return JsonResponse([], safe=False)

def custom_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Ищем пользователя по email
        try:
            user = User.objects.get(email=email)
            if user.check_password(password):
                auth_login(request, user)
                return redirect('/users/list/')
            else:
                return render(request, 'users/login.html', {'error': 'Неверный пароль'})
        except User.DoesNotExist:
            return render(request, 'users/login.html', {'error': 'Пользователь с таким email не найден'})
    
    return render(request, 'users/login.html')
def custom_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        try:
            user = User.objects.get(email=email)
            if user.check_password(password):
                login(request, user)
                return redirect('/users/list/')
            else:
                return render(request, 'users/login.html', {'error': 'Неверный пароль'})
        except User.DoesNotExist:
            return render(request, 'users/login.html', {'error': 'Пользователь с таким email не найден'})
    
    return render(request, 'users/login.html')
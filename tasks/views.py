from django.shortcuts import render, get_object_or_404, redirect
from .models import Task
from .forms import TaskForm
from django.contrib import messages

def task_list(request):
    status_filter = request.GET.get('status', 'all')
    search_query  = request.GET.get('search', '')
    tasks = Task.objects.all()

    if status_filter != 'all':
        tasks = tasks.filter(status=status_filter)

    if search_query:
        tasks = tasks.filter(title__icontains=search_query) | \
                tasks.filter(description__icontains=search_query)

    filters = [
        ('all',        'All Tasks',  ''),
        ('incomplete', 'Incomplete', 'red'),
        ('ongoing',    'Ongoing',    'yellow'),
        ('completed',  'Completed',  'green'),
    ]

    context = {
        'tasks':         tasks,
        'status_filter': status_filter,
        'search_query':  search_query,
        'filters':       filters,
        'total':         Task.objects.count(),
        'completed':     Task.objects.filter(status='completed').count(),
        'ongoing':       Task.objects.filter(status='ongoing').count(),
        'incomplete':    Task.objects.filter(status='incomplete').count(),
    }
    return render(request, 'tasks/task_list.html', context)

def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Task created successfully!')
            return redirect('task_list')
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'action': 'Create'})


def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, '✏️ Task updated successfully!')
            return redirect('task_list')
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'action': 'Edit'})


def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        task.delete()
        messages.success(request, '🗑️ Task deleted successfully!')
        return redirect('task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


def task_mark_complete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.status = 'completed'
    task.save()
    messages.success(request, f'🎉 "{task.title}" marked as completed!')
    return redirect('task_list')
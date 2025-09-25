# lti_attendance/views.py
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from django.views.decorators.http import require_http_methods
from .models import AttendanceSession, AttendanceRecord
from django.utils import timezone

@csrf_exempt
@require_http_methods(["POST"])
def lti_launch(request):
    """
    Упрощенный LTI launch handler без внешних зависимостей
    """
    try:
        # Получаем параметры из LTI launch запроса
        course_id = request.POST.get('custom_canvas_course_id', 'unknown_course')
        user_id = request.POST.get('custom_canvas_user_id', 'unknown_user')
        roles = request.POST.get('roles', 'Student')
        user_name = request.POST.get('lis_person_name_full', 'Unknown User')
        
        # Для отладки - выводим полученные параметры
        print(f"LTI Launch Received: Course: {course_id}, User: {user_id}, Roles: {roles}")
        
        # Сохраняем в сессии
        request.session['course_id'] = course_id
        request.session['user_id'] = user_id
        request.session['roles'] = roles
        request.session['user_name'] = user_name
        
        # Проверяем роль (Instructor или TeachingAssistant)
        is_instructor = any(role in roles for role in ['Instructor', 'TeachingAssistant', 'urn:lti:role:ims/lis/Instructor'])
        
        # Создаем или получаем сессию посещаемости на сегодня
        today = timezone.now().date()
        session, created = AttendanceSession.objects.get_or_create(
            course_id=course_id,
            session_date=today,
            defaults={'session_name': f'Attendance - {today}'}
        )
        
        # Если пользователь студент - отмечаем посещаемость
        if not is_instructor and user_id != 'unknown_user':
            record, created = AttendanceRecord.objects.get_or_create(
                session=session,
                user_id=user_id,
                defaults={
                    'status': 'present',
                    'user_name': user_name
                }
            )
            if not created:
                # Если запись уже существует, обновляем timestamp
                record.save()
        
        # Подготавливаем данные для отображения
        if is_instructor:
            records = AttendanceRecord.objects.filter(session=session).order_by('-timestamp')
            present_count = records.filter(status='present').count()
            absent_count = records.filter(status='absent').count()
        else:
            # Для студентов показываем только их запись
            student_record = AttendanceRecord.objects.filter(session=session, user_id=user_id).first()
            records = [student_record] if student_record else []
            present_count = 1 if student_record and student_record.status == 'present' else 0
            absent_count = 0
        
        context = {
            'course_id': course_id,
            'user_id': user_id,
            'user_name': user_name,
            'is_instructor': is_instructor,
            'session': session,
            'records': records,
            'present_count': present_count,
            'absent_count': absent_count,
            'total_count': len(records),
            'today': today.strftime('%B %d, %Y'),
            'launch_params': dict(request.POST) if is_instructor else None  # Для отладки
        }
        
        return render(request, 'lti_attendance/dashboard.html', context)
        
    except Exception as e:
        # Обработка ошибок для отладки
        error_context = {
            'error_message': str(e),
            'post_data': dict(request.POST) if request.method == 'POST' else {}
        }
        return render(request, 'lti_attendance/error.html', error_context)

def test_view(request):
    """
    Тестовая страница для проверки без LTI
    """
    context = {
        'course_id': 'test_course_123',
        'user_id': 'test_user_456',
        'user_name': 'Test User',
        'is_instructor': True,
        'today': timezone.now().strftime('%B %d, %Y')
    }
    return render(request, 'lti_attendance/dashboard.html', context)

def lti_config_xml(request):
    """Возвращает XML конфигурацию для Canvas"""
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<cartridge_basiclti_link xmlns="http://www.imsglobal.org/xsd/imslticc_v1p0"
    xmlns:blti="http://www.imsglobal.org/xsd/imsbasiclti_v1p0"
    xmlns:lticm="http://www.imsglobal.org/xsd/imslticm_v1p0"
    xmlns:lticp="http://www.imsglobal.org/xsd/imslticp_v1p0">
    
    <blti:title>Attendance Tool</blti:title>
    <blti:description>Automated attendance tracking tool</blti:description>
    <blti:launch_url>https://ваш-домен.com/lti/launch/</blti:launch_url>
    
    <blti:extensions platform="canvas.instructure.com">
        <lticm:property name="tool_id">attendance_tool</lticm:property>
        <lticm:property name="privacy_level">public</lticm:property>
        
        <lticm:options name="course_navigation">
            <lticm:property name="url">https://ваш-домен.com/lti/launch/</lticm:property>
            <lticm:property name="text">Attendance</lticm:property>
            <lticm:property name="visibility">public</lticm:property>
        </lticm:options>
    </blti:extensions>
    
    <blti:custom>
        <lticm:property name="canvas_course_id">$Canvas.course.id</lticm:property>
        <lticm:property name="canvas_user_id">$Canvas.user.id</lticm:property>
        <lticm:property name="canvas_user_name">$Canvas.user.name</lticm:property>
    </blti:custom>
</cartridge_basiclti_link>"""
    
    return HttpResponse(xml_content, content_type='application/xml')
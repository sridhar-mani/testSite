from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import Course, Enrollment, Lesson, LessonProgress


class CourseViewsTestCase(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='jane', password='pass1234')
        self.course = Course.objects.create(
            title='Django Basics',
            short_description='Intro',
            long_description='Long intro',
        )
        self.lesson = Lesson.objects.create(course=self.course, title='Lesson 1', content='Content')

    def test_course_list_page(self):
        response = self.client.get(reverse('courses:course_list'))
        self.assertContains(response, 'Django Basics')

    def test_enroll_requires_login(self):
        enroll_url = reverse('courses:course_enroll', args=[self.course.pk])
        response = self.client.post(enroll_url)
        self.assertEqual(response.status_code, 302)

    def test_enroll_and_lesson_progress(self):
        client = Client()
        client.login(username='jane', password='pass1234')

        enroll_url = reverse('courses:course_enroll', args=[self.course.pk])
        client.post(enroll_url)
        self.assertTrue(Enrollment.objects.filter(user=self.user, course=self.course).exists())

        lesson_url = reverse('courses:lesson_detail', args=[self.course.pk, self.lesson.pk])
        client.get(lesson_url)
        self.assertTrue(LessonProgress.objects.filter(user=self.user, lesson=self.lesson).exists())

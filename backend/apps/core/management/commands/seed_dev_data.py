"""Idempotent development data seeder for testing all three RBAC roles."""

import os
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.attendance.models import AttendanceRecord
from apps.departments.models import Department, Designation
from apps.employees.models import Employee
from apps.leaves.models import LeaveBalance, LeaveRequest, LeaveType
from apps.payroll.models import PayrollRecord, SalaryStructure


class Command(BaseCommand):
    """Seed safe development records for ADMIN, HR_MANAGER, and EMPLOYEE roles."""

    help = "Seed development data across departments, employees, attendance, leaves, and payroll."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--password",
            type=str,
            default=os.getenv("DEV_SEED_PASSWORD", ""),
            help="Password for seeded dev accounts (or set DEV_SEED_PASSWORD env var).",
        )
        parser.add_argument(
            "--allow-non-debug",
            action="store_true",
            help="Explicitly allow running when DJANGO_DEBUG is False.",
        )

    def handle(self, *args, **options) -> None:
        if not settings.DEBUG and not options["allow_non_debug"]:
            raise CommandError("Refusing to seed data when DEBUG=False. Pass --allow-non-debug if intentional.")

        password = (options["password"] or "").strip()
        if len(password) < 8:
            raise CommandError(
                "Provide a development password (>= 8 chars) via --password or DEV_SEED_PASSWORD."
            )

        today = timezone.localdate()
        now = timezone.now()

        with transaction.atomic():
            departments = {}
            for name in ("IT", "HR", "Finance", "Marketing", "Operations"):
                dept, _ = Department.objects.get_or_create(name=name)
                departments[name] = dept

            designations = {}
            for title, dept_name in (
                ("Software Developer", "IT"),
                ("QA Engineer", "IT"),
                ("HR Manager", "HR"),
                ("Accountant", "Finance"),
                ("System Administrator", "IT"),
            ):
                desig, _ = Designation.objects.get_or_create(
                    department=departments[dept_name],
                    title=title,
                )
                designations[title] = desig

            users_spec = [
                ("admin@smarthr.local", "Kamalesh", "S", User.Role.ADMIN, True, True),
                ("hr@smarthr.local", "Priya", "Sharma", User.Role.HR_MANAGER, False, False),
                ("employee@smarthr.local", "Rahul", "Kumar", User.Role.EMPLOYEE, False, False),
                ("arjun@smarthr.local", "Arjun", "Reddy", User.Role.EMPLOYEE, False, False),
            ]
            users = {}
            for email, first, last, role, is_staff, is_super in users_spec:
                user, created = User.objects.get_or_create(
                    email=email,
                    defaults={
                        "first_name": first,
                        "last_name": last,
                        "role": role,
                        "is_staff": is_staff,
                        "is_superuser": is_super,
                        "is_active": True,
                    },
                )
                if created:
                    user.set_password(password)
                    user.save()
                users[email] = user

            employees_spec = [
                ("admin@smarthr.local", "Kamalesh", "S", "IT", "System Administrator", "55000.00", "8000.00", "3000.00"),
                ("hr@smarthr.local", "Priya", "Sharma", "HR", "HR Manager", "42000.00", "6000.00", "2500.00"),
                ("employee@smarthr.local", "Rahul", "Kumar", "IT", "Software Developer", "30000.00", "5000.00", "2000.00"),
                ("arjun@smarthr.local", "Arjun", "Reddy", "Finance", "Accountant", "28000.00", "4000.00", "1500.00"),
            ]
            employees = {}
            for email, first, last, dept_name, desig_title, basic, allow, deduct in employees_spec:
                emp, _ = Employee.objects.get_or_create(
                    email=email,
                    defaults={
                        "user": users[email],
                        "first_name": first,
                        "last_name": last,
                        "department": departments[dept_name],
                        "designation": designations[desig_title],
                        "date_of_joining": today - timedelta(days=90),
                    },
                )
                employees[email] = emp

                SalaryStructure.objects.get_or_create(
                    employee=emp,
                    defaults={
                        "basic_salary": Decimal(basic),
                        "allowances": Decimal(allow),
                        "deductions": Decimal(deduct),
                        "currency": "INR",
                    },
                )

            leave_types = {}
            for name, days in (
                ("Casual Leave", 12),
                ("Sick Leave", 8),
                ("Earned Leave", 15),
                ("Personal Leave", 5),
            ):
                lt, _ = LeaveType.objects.get_or_create(
                    name=name,
                    defaults={"default_days_per_year": days, "is_paid": True},
                )
                leave_types[name] = lt

            for emp in employees.values():
                for lt in leave_types.values():
                    LeaveBalance.objects.get_or_create(
                        employee=emp,
                        leave_type=lt,
                        year=today.year,
                        defaults={
                            "allocated_days": Decimal(lt.default_days_per_year),
                            "used_days": Decimal("0.00"),
                            "remaining_days": Decimal(lt.default_days_per_year),
                        },
                    )

            rahul = employees["employee@smarthr.local"]
            AttendanceRecord.objects.get_or_create(
                employee=rahul,
                date=today - timedelta(days=1),
                defaults={
                    "check_in_time": now - timedelta(days=1, hours=9),
                    "check_out_time": now - timedelta(days=1, hours=1),
                    "status": AttendanceRecord.Status.PRESENT,
                },
            )
            LeaveRequest.objects.get_or_create(
                employee=rahul,
                leave_type=leave_types["Casual Leave"],
                start_date=today + timedelta(days=5),
                end_date=today + timedelta(days=6),
                defaults={
                    "total_days": Decimal("2.00"),
                    "reason": "Seeded sample pending leave request",
                    "status": LeaveRequest.Status.PENDING,
                },
            )

            struct = rahul.salary_structure
            PayrollRecord.objects.get_or_create(
                employee=rahul,
                pay_period_month=today.month,
                pay_period_year=today.year,
                defaults={
                    "salary_structure": struct,
                    "working_days": 22,
                    "payable_days": Decimal("22.00"),
                    "basic_salary": struct.basic_salary,
                    "allowances": struct.allowances,
                    "gross_salary": struct.gross_salary,
                    "total_deductions": struct.deductions,
                    "net_salary": struct.net_salary,
                    "payment_status": PayrollRecord.PaymentStatus.FINALIZED,
                    "generated_by": users["admin@smarthr.local"],
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Development data seeded for admin@smarthr.local, hr@smarthr.local, employee@smarthr.local."
            )
        )

from django.contrib import admin, messages
from django.core.mail import send_mail
from django.conf import settings
from .models import Employee, LeaveRequest


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'department', 'date_joined')
    search_fields = ('user__username', 'user__email', 'department')
    ordering = ('id',)


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = (
        'employee_id_display',
        'employee',
        'leave_type',
        'start_date',
        'end_date',
        'short_reason',
        'status',
        'applied_on',
    )
    list_filter = ('status', 'leave_type', 'applied_on')
    search_fields = ('employee__user__username', 'employee__user__email', 'reason')
    ordering = ('employee__id',)

    # ✅ Actions shown in dropdown
    actions = ['approve_selected', 'reject_selected', ]

    # --- Action: Approve Selected ---
    def approve_selected(self, request, queryset):
        count = 0
        for leave in queryset:
            if leave.status != LeaveRequest.STATUS_APPROVED:
                leave.status = LeaveRequest.STATUS_APPROVED
                leave.save()
                count += 1

                # ✉️ Send approval email
                try:
                    send_mail(
                        subject='Leave Approved ✅',
                        message=(
                            f"Hello {leave.employee.user.first_name or leave.employee.user.username},\n\n"
                            f"Your leave request has been approved.\n\n"
                            f"📅 Dates: {leave.start_date} → {leave.end_date}\n"
                            f"🏢 Department: {leave.employee.department}\n"
                            f"📝 Reason: {leave.reason or 'No reason provided.'}\n\n"
                            f"Regards,\nHR Team"
                        ),
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[leave.employee.user.email],
                        fail_silently=False,  # set True if you don't want errors to show
                    )
                except Exception as e:
                    self.message_user(request, f"Email failed: {e}", messages.WARNING)

        self.message_user(request, f"{count} leave request(s) approved and employees notified.", messages.SUCCESS)
    approve_selected.short_description = "Approve selected leave requests"

    # --- Action: Reject Selected ---
    def reject_selected(self, request, queryset):
        count = 0
        for leave in queryset:
            if leave.status != LeaveRequest.STATUS_REJECTED:
                leave.status = LeaveRequest.STATUS_REJECTED
                leave.save()
                count += 1

                # ✉️ Send rejection email
                try:
                    send_mail(
                        subject='Leave Rejected ❌',
                        message=(
                            f"Hello {leave.employee.user.first_name or leave.employee.user.username},\n\n"
                            f"Unfortunately, your leave request could not be approved.\n\n"
                            f"📅 Dates: {leave.start_date} → {leave.end_date}\n"
                            f"🏢 Department: {leave.employee.department}\n"
                            f"📝 Reason: {leave.reason or 'No reason provided.'}\n\n"
                            f"If you have questions, please contact the HR department.\n\n"
                            f"Regards,\nHR Team"
                        ),
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[leave.employee.user.email],
                        fail_silently=False,
                    )
                except Exception as e:
                    self.message_user(request, f"Email failed: {e}", messages.WARNING)

        self.message_user(request, f"{count} leave request(s) rejected and employees notified.", messages.WARNING)
    reject_selected.short_description = "Reject selected leave requests"

    # --- Action: Delete Selected ---
    def delete_selected_leave_requests(self, request, queryset):
        count = queryset.count()
        queryset.delete()
        self.message_user(request, f"{count} leave request(s) deleted successfully.", messages.ERROR)
    delete_selected_leave_requests.short_description = "Delete selected leave requests"

    # --- Employee ID Display ---
    def employee_id_display(self, obj):
        return obj.employee.id
    employee_id_display.short_description = 'Employee ID'

    # --- Short Reason Display ---
    def short_reason(self, obj):
        if not obj.reason:
            return "—"
        return obj.reason[:80] + "…" if len(obj.reason) > 80 else obj.reason
    short_reason.short_description = 'Reason'
    short_reason.admin_order_field = 'reason'

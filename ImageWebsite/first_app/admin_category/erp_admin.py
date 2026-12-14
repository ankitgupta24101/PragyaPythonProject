from django.contrib import admin
from django.contrib.auth import get_user_model
from django.utils.html import mark_safe
from import_export.admin import ImportExportModelAdmin
from import_export import resources, fields
from import_export.widgets import ForeignKeyWidget

from ..models import (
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


@admin.register(ERPCompanySettings)
class ERPCompanySettingsAdmin(ImportExportModelAdmin):
    list_display = ('company_name', 'erp_title', 'is_active', 'logo_preview')
    list_editable = ('is_active',)
    readonly_fields = ('logo_preview', 'banner_preview')

    def logo_preview(self, obj):
        if obj.logo:
            return mark_safe(f'<img src="{obj.logo.url}" style="max-height: 50px; border-radius: 5px;" />')
        return "No Logo"
    logo_preview.short_description = 'Logo'

    def banner_preview(self, obj):
        if obj.hero_banner:
            return mark_safe(f'<img src="{obj.hero_banner.url}" style="max-height: 90px; border-radius: 6px;" />')
        return "No Banner"
    banner_preview.short_description = 'Hero Banner'


@admin.register(ERPVendor)
class ERPVendorAdmin(ImportExportModelAdmin):
    list_display = ('name', 'contact_person', 'phone', 'email', 'gst_number', 'created_at')
    search_fields = ('name', 'contact_person', 'phone', 'gst_number')
    ordering = ('name',)


@admin.register(ERPInventoryItem)
class ERPInventoryItemAdmin(ImportExportModelAdmin):
    list_display = ('sku', 'name', 'category', 'quantity', 'unit', 'reorder_level', 'unit_cost', 'low_stock_flag', 'updated_at')
    list_filter = ('category',)
    list_editable = ('quantity', 'reorder_level', 'unit_cost')
    search_fields = ('sku', 'name')
    ordering = ('name',)

    @admin.display(boolean=True, description='Low Stock')
    def low_stock_flag(self, obj):
        return obj.is_low_stock


class ERPPurchaseOrderResource(resources.ModelResource):
    vendor = fields.Field(
        column_name='vendor',
        attribute='vendor',
        widget=ForeignKeyWidget(ERPVendor, field='name')
    )
    item = fields.Field(
        column_name='item',
        attribute='item',
        widget=ForeignKeyWidget(ERPInventoryItem, field='sku')
    )

    class Meta:
        model = ERPPurchaseOrder
        fields = ('id', 'po_number', 'vendor', 'item', 'quantity', 'total_amount', 'status', 'order_date', 'expected_date')


@admin.register(ERPPurchaseOrder)
class ERPPurchaseOrderAdmin(ImportExportModelAdmin):
    resource_classes = [ERPPurchaseOrderResource]
    list_display = ('po_number', 'vendor', 'item', 'quantity', 'total_amount', 'status', 'order_date', 'expected_date')
    list_filter = ('status', 'order_date')
    list_editable = ('status',)
    search_fields = ('po_number', 'vendor__name', 'item__name', 'item__sku')
    autocomplete_fields = ['vendor', 'item']
    ordering = ('-order_date',)


class ERPQualityInspectionInline(admin.TabularInline):
    model = ERPQualityInspection
    extra = 1
    autocomplete_fields = ['inspector']


@admin.register(ERPProductionOrder)
class ERPProductionOrderAdmin(ImportExportModelAdmin):
    list_display = ('order_number', 'product_name', 'current_stage', 'produced_quantity', 'target_quantity', 'completion_display', 'is_job_work', 'is_completed', 'due_date')
    list_filter = ('current_stage', 'is_job_work', 'is_completed')
    list_editable = ('current_stage', 'produced_quantity', 'is_completed')
    search_fields = ('order_number', 'product_name')
    inlines = [ERPQualityInspectionInline]
    ordering = ('-start_date',)

    @admin.display(description='Progress')
    def completion_display(self, obj):
        return f"{obj.completion_percentage}%"


class ERPQualityInspectionResource(resources.ModelResource):
    production_order = fields.Field(
        column_name='production_order',
        attribute='production_order',
        widget=ForeignKeyWidget(ERPProductionOrder, field='order_number')
    )
    inspector = fields.Field(
        column_name='inspector',
        attribute='inspector',
        widget=ForeignKeyWidget(get_user_model(), field='email')
    )

    class Meta:
        model = ERPQualityInspection
        fields = ('id', 'production_order', 'inspector', 'checked_qty', 'passed_qty', 'rejected_qty', 'result', 'remarks')


@admin.register(ERPQualityInspection)
class ERPQualityInspectionAdmin(ImportExportModelAdmin):
    resource_classes = [ERPQualityInspectionResource]
    list_display = ('production_order', 'inspector', 'checked_qty', 'passed_qty', 'rejected_qty', 'result', 'inspected_at')
    list_filter = ('result', 'inspected_at')
    list_editable = ('result',)
    search_fields = ('production_order__order_number', 'production_order__product_name', 'inspector__name')
    autocomplete_fields = ['production_order', 'inspector']
    ordering = ('-inspected_at',)


@admin.register(ERPMachine)
class ERPMachineAdmin(ImportExportModelAdmin):
    list_display = ('machine_code', 'name', 'plant_location', 'running_hours', 'maintenance_threshold_hours', 'status', 'maintenance_flag', 'last_serviced')
    list_filter = ('status', 'plant_location')
    list_editable = ('running_hours', 'status')
    search_fields = ('machine_code', 'name', 'plant_location')
    ordering = ('machine_code',)

    @admin.display(boolean=True, description='Needs Service')
    def maintenance_flag(self, obj):
        return obj.needs_maintenance


@admin.register(ERPSalesOrder)
class ERPSalesOrderAdmin(ImportExportModelAdmin):
    list_display = ('order_number', 'customer_name', 'product_name', 'quantity', 'total_amount', 'status', 'order_date', 'dispatch_date')
    list_filter = ('status', 'order_date')
    list_editable = ('status',)
    search_fields = ('order_number', 'customer_name', 'product_name')
    ordering = ('-order_date',)


@admin.register(ERPFinancialRecord)
class ERPFinancialRecordAdmin(ImportExportModelAdmin):
    list_display = ('record_type', 'category', 'amount', 'reference_no', 'record_date')
    list_filter = ('record_type', 'record_date')
    search_fields = ('category', 'reference_no', 'notes')
    date_hierarchy = 'record_date'
    ordering = ('-record_date',)


class ERPAttendanceInline(admin.TabularInline):
    model = ERPAttendance
    extra = 1


@admin.register(ERPEmployee)
class ERPEmployeeAdmin(ImportExportModelAdmin):
    list_display = ('employee_id', 'full_name', 'designation', 'department', 'base_salary', 'is_active', 'joined_date')
    list_filter = ('department', 'is_active')
    list_editable = ('is_active',)
    search_fields = ('employee_id', 'full_name', 'designation', 'department')
    autocomplete_fields = ['user']
    inlines = [ERPAttendanceInline]
    ordering = ('employee_id',)


class ERPAttendanceResource(resources.ModelResource):
    employee = fields.Field(
        column_name='employee',
        attribute='employee',
        widget=ForeignKeyWidget(ERPEmployee, field='employee_id')
    )

    class Meta:
        model = ERPAttendance
        fields = ('id', 'employee', 'date', 'status', 'check_in', 'check_out')


@admin.register(ERPAttendance)
class ERPAttendanceAdmin(ImportExportModelAdmin):
    resource_classes = [ERPAttendanceResource]
    list_display = ('employee', 'date', 'status', 'check_in', 'check_out')
    list_filter = ('status', 'date')
    list_editable = ('status',)
    search_fields = ('employee__full_name', 'employee__employee_id')
    autocomplete_fields = ['employee']
    ordering = ('-date',)


@admin.register(ERPAlert)
class ERPAlertAdmin(ImportExportModelAdmin):
    list_display = ('title', 'severity', 'is_read', 'created_at')
    list_filter = ('severity', 'is_read', 'created_at')
    list_editable = ('is_read',)
    search_fields = ('title', 'message')
    ordering = ('-created_at',)
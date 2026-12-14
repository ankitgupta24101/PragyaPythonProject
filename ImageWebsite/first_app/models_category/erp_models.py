from django.db import models
from django.conf import settings
from django.db.models.signals import post_save, post_delete
from django.core.cache import cache
from django.utils.timezone import now
from ..models import custom_image_storage


class ERPCompanySettings(models.Model):
    company_name = models.CharField(max_length=150, default="CHW FORGE PVT. LTD.")
    company_tagline = models.CharField(max_length=200, default="Forging a Stronger Tomorrow")
    erp_title = models.CharField(max_length=150, default="PRAGYASAVARNA ERP")
    erp_subtitle = models.CharField(max_length=255, default="Integrated. Intelligent. Future-Ready.")
    logo = models.ImageField(
        storage=custom_image_storage,
        upload_to='ERP/Branding/',
        blank=True,
        null=True,
        help_text="Upload company logo here"
    )
    hero_banner = models.ImageField(
        storage=custom_image_storage,
        upload_to='ERP/Branding/',
        blank=True,
        null=True,
        help_text="Upload ERP hero banner image here"
    )

    is_active = models.BooleanField(default=False, help_text="Check to make this the active ERP company")
    def save(self, *args, **kwargs):
        if self.is_active:
            ERPCompanySettings.objects.exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "ERP Company Settings"
        verbose_name_plural = "ERP Company Settings"

    def __str__(self):
        return f"{self.company_name} - {self.erp_title}"


class ERPVendor(models.Model):
    name = models.CharField(max_length=150)
    contact_person = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    gst_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "ERP Vendor"
        verbose_name_plural = "ERP Vendors"

    def __str__(self):
        return self.name


class ERPInventoryItem(models.Model):
    CATEGORY_CHOICES = [
        ('RAW', 'Raw Material'),
        ('WIP', 'In Process'),
        ('FINISHED', 'Finished Goods'),
    ]

    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='RAW')
    quantity = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    unit = models.CharField(max_length=20, default='kg')
    reorder_level = models.DecimalField(max_digits=12, decimal_places=2, default=10)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "ERP Inventory Item"
        verbose_name_plural = "ERP Inventory Items"

    @property
    def total_value(self):
        return self.quantity * self.unit_cost

    @property
    def is_low_stock(self):
        return self.quantity <= self.reorder_level

    def __str__(self):
        return f"{self.name} ({self.quantity} {self.unit})"


class ERPPurchaseOrder(models.Model):
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('ORDERED', 'Ordered'),
        ('RECEIVED', 'Received'),
        ('CANCELLED', 'Cancelled'),
    ]

    po_number = models.CharField(max_length=40, unique=True)
    vendor = models.ForeignKey(ERPVendor, on_delete=models.CASCADE, related_name='purchase_orders')
    item = models.ForeignKey(ERPInventoryItem, on_delete=models.CASCADE, related_name='purchase_orders')
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ORDERED')
    order_date = models.DateField(default=now)
    expected_date = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "ERP Purchase Order"
        verbose_name_plural = "ERP Purchase Orders"

    def __str__(self):
        return f"{self.po_number} - {self.vendor.name}"


class ERPProductionOrder(models.Model):
    STAGE_CHOICES = [
        ('RAW_MATERIAL', 'Raw Material'),
        ('FORGING', 'Forging'),
        ('HEAT_TREATMENT', 'Heat Treatment'),
        ('QUALITY_CHECK', 'Quality Check'),
        ('READY_DISPATCH', 'Ready for Dispatch'),
    ]

    order_number = models.CharField(max_length=40, unique=True)
    product_name = models.CharField(max_length=150)
    product_image = models.ImageField(
        storage=custom_image_storage,
        upload_to='ERP/Production/',
        blank=True,
        null=True,
        help_text="Upload production/forging preview image here"
    )
    target_quantity = models.PositiveIntegerField()
    produced_quantity = models.PositiveIntegerField(default=0)
    current_stage = models.CharField(max_length=25, choices=STAGE_CHOICES, default='RAW_MATERIAL')
    raw_material_pct = models.PositiveIntegerField(default=100)
    forging_pct = models.PositiveIntegerField(default=0)
    heat_treatment_pct = models.PositiveIntegerField(default=0)
    quality_check_pct = models.PositiveIntegerField(default=0)
    is_job_work = models.BooleanField(default=False)
    is_completed = models.BooleanField(default=False)
    start_date = models.DateField(auto_now_add=True)
    due_date = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "ERP Production Order"
        verbose_name_plural = "ERP Production Orders"

    @property
    def completion_percentage(self):
        if self.target_quantity == 0:
            return 0
        return min(100, round((self.produced_quantity / self.target_quantity) * 100))

    def __str__(self):
        return f"{self.order_number} - {self.product_name}"


class ERPQualityInspection(models.Model):
    RESULT_CHOICES = [
        ('PENDING', 'Pending'),
        ('PASSED', 'Passed'),
        ('REJECTED', 'Rejected'),
        ('REWORK', 'Rework Required'),
    ]

    production_order = models.ForeignKey(ERPProductionOrder, on_delete=models.CASCADE, related_name='qc_checks')
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='erp_qc_inspections'
    )
    checked_qty = models.PositiveIntegerField()
    passed_qty = models.PositiveIntegerField()
    rejected_qty = models.PositiveIntegerField(default=0)
    result = models.CharField(max_length=20, choices=RESULT_CHOICES, default='PENDING')
    remarks = models.TextField(blank=True)
    inspected_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "ERP Quality Inspection"
        verbose_name_plural = "ERP Quality Inspections"

    def __str__(self):
        return f"QC {self.production_order.order_number} - {self.result}"


class ERPMachine(models.Model):
    STATUS_CHOICES = [
        ('RUNNING', 'Running'),
        ('IDLE', 'Idle'),
        ('MAINTENANCE', 'Maintenance Required'),
        ('DOWN', 'Breakdown'),
    ]

    machine_code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=120)
    plant_location = models.CharField(max_length=100, default='Plant A')
    running_hours = models.PositiveIntegerField(default=0)
    maintenance_threshold_hours = models.PositiveIntegerField(default=500)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='RUNNING')
    last_serviced = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "ERP Machine"
        verbose_name_plural = "ERP Machines"

    @property
    def needs_maintenance(self):
        return self.running_hours >= self.maintenance_threshold_hours or self.status == 'MAINTENANCE'

    def __str__(self):
        return f"{self.machine_code} - {self.name}"


class ERPSalesOrder(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('IN_PRODUCTION', 'In Production'),
        ('DISPATCHED', 'Dispatched'),
        ('DELIVERED', 'Delivered'),
    ]

    order_number = models.CharField(max_length=40, unique=True)
    customer_name = models.CharField(max_length=150)
    product_name = models.CharField(max_length=150)
    quantity = models.PositiveIntegerField()
    total_amount = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    order_date = models.DateField(auto_now_add=True)
    dispatch_date = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "ERP Sales Order"
        verbose_name_plural = "ERP Sales Orders"

    def __str__(self):
        return f"{self.order_number} - {self.customer_name}"


class ERPFinancialRecord(models.Model):
    TYPE_CHOICES = [
        ('REVENUE', 'Revenue'),
        ('EXPENSE', 'Expense'),
    ]

    record_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    category = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    reference_no = models.CharField(max_length=50, blank=True)
    record_date = models.DateField(default=now)
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = "ERP Financial Record"
        verbose_name_plural = "ERP Financial Records"

    def __str__(self):
        return f"{self.record_type} - ₹{self.amount}"


class ERPEmployee(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='erp_employee_profile'
    )
    employee_id = models.CharField(max_length=30, unique=True)
    full_name = models.CharField(max_length=120)
    designation = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    base_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    joined_date = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = "ERP Employee"
        verbose_name_plural = "ERP Employees"

    def __str__(self):
        return f"{self.employee_id} - {self.full_name}"


class ERPAttendance(models.Model):
    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
        ('LEAVE', 'On Leave'),
    ]

    employee = models.ForeignKey(ERPEmployee, on_delete=models.CASCADE, related_name='attendance_logs')
    date = models.DateField(default=now)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PRESENT')
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)

    class Meta:
        unique_together = ('employee', 'date')
        verbose_name = "ERP Attendance"
        verbose_name_plural = "ERP Attendance Records"

    def __str__(self):
        return f"{self.employee.full_name} - {self.date} ({self.status})"


class ERPAlert(models.Model):
    SEVERITY_CHOICES = [
        ('CRITICAL', 'Critical'),
        ('WARNING', 'Warning'),
        ('INFO', 'Info'),
        ('SUCCESS', 'Success'),
    ]

    title = models.CharField(max_length=200)
    message = models.CharField(max_length=255, blank=True)
    severity = models.CharField(max_length=15, choices=SEVERITY_CHOICES, default='INFO')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "ERP Alert"
        verbose_name_plural = "ERP Alerts"

    def __str__(self):
        return f"[{self.severity}] {self.title}"


# ==========================================
# ERP Cache Invalidation Tripwire
# ==========================================
ERP_CACHED_MODELS = [
    ERPCompanySettings,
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
]


def clear_erp_dashboard_cache(sender, instance, **kwargs):
    cache.delete('erp_dashboard_data')
    print(f"DEBUG: 'erp_dashboard_data' cache cleared due to {sender.__name__} update!")


for _erp_model in ERP_CACHED_MODELS:
    post_save.connect(clear_erp_dashboard_cache, sender=_erp_model)
    post_delete.connect(clear_erp_dashboard_cache, sender=_erp_model)
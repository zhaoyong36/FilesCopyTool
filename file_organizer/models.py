from django.db import models

class SourcePath(models.Model):
    path = models.CharField(max_length=512, verbose_name="监控路径")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "监控路径"
        verbose_name_plural = "监控路径"

    def __str__(self):
        return self.path

class AppConfig(models.Model):
    target_path = models.CharField(max_length=512, verbose_name="目标根目录", default="D:/OrganizedFiles")
    interval_seconds = models.IntegerField(default=60, verbose_name="循环间隔(秒)")
    is_running = models.BooleanField(default=False, verbose_name="是否正在运行")
    last_run_at = models.DateTimeField(null=True, blank=True, verbose_name="上次运行时间")
    
    # Progress tracking fields
    current_status = models.CharField(max_length=100, default="就绪", verbose_name="当前状态")
    files_processed = models.IntegerField(default=0, verbose_name="已处理文件数")
    total_files_found = models.IntegerField(default=0, verbose_name="发现文件总数")

    class Meta:
        verbose_name = "系统配置"
        verbose_name_plural = "系统配置"

    def save(self, *args, **kwargs):
        # Ensure only one config exists
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj

class FileLog(models.Model):
    filename = models.CharField(max_length=255, verbose_name="文件名")
    source_path = models.CharField(max_length=512, verbose_name="源路径")
    dest_path = models.CharField(max_length=512, verbose_name="目标路径")
    status = models.CharField(max_length=20, default="Success", verbose_name="状态")
    message = models.TextField(blank=True, verbose_name="信息")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="时间")

    class Meta:
        verbose_name = "归纳日志"
        verbose_name_plural = "归纳日志"
        ordering = ['-created_at']

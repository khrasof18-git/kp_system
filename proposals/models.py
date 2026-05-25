from django.db import models
from decimal import Decimal


class Proposal(models.Model):

    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('final', 'Финальный'),
    ]

    title = models.CharField(
        max_length=255
    )

    proposal_number = models.CharField(
        max_length=100,
        blank=True
    )

    client_name = models.CharField(
        max_length=255
    )

    bitrix_deal_id = models.IntegerField(
        null=True,
        blank=True
    )

    total_sum = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def calculate_total(self):

        total = 0

        for line in self.lines.all():

            for node in line.nodes.all():

                for equipment in node.equipments.all():
                    total += equipment.total_price()

        for service in self.services.all():
            total += service.total_price()

        return total

    def calculate_vat(self):

        return self.calculate_total() * Decimal('0.2')


    def calculate_total_with_vat(self):

        return (
            self.calculate_total() +
            self.calculate_vat()
        )

    def __str__(self):
        return self.title

class Line(models.Model):

    LINE_TYPE_CHOICES = [
        ('auto', 'Автоматическая'),
        ('manual', 'Ручная'),
    ]

    proposal = models.ForeignKey(
        Proposal,
        on_delete=models.CASCADE,
        related_name='lines'
    )

    name = models.CharField(
        max_length=255
    )

    line_type = models.CharField(
        max_length=20,
        choices=LINE_TYPE_CHOICES
    )

    quantity = models.IntegerField(
        default=1
    )

    description = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name

class Node(models.Model):

    NODE_TYPE_CHOICES = [
        ('serialization', 'Сериализация'),
        ('aggregation_0', 'Агрегация 0 уровня'),
        ('aggregation_1', 'Агрегация 1 уровня'),
        ('aggregation_2', 'Агрегация 2 уровня'),
    ]

    line = models.ForeignKey(
        Line,
        on_delete=models.CASCADE,
        related_name='nodes'
    )

    node_type = models.CharField(
        max_length=50,
        choices=NODE_TYPE_CHOICES
    )

    productivity = models.IntegerField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f'{self.get_node_type_display()}'

class Equipment(models.Model):

    node = models.ForeignKey(
        Node,
        on_delete=models.CASCADE,
        related_name='equipments'
    )

    name = models.CharField(
        max_length=255
    )

    article = models.CharField(
        max_length=100,
        blank=True
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    quantity = models.IntegerField(
        default=1
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def total_price(self):
        return self.price * self.quantity

    def __str__(self):
        return self.name

class Service(models.Model):

    proposal = models.ForeignKey(
        Proposal,
        on_delete=models.CASCADE,
        related_name='services'
    )

    name = models.CharField(
        max_length=255
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    quantity = models.IntegerField(
        default=1
    )

    def total_price(self):

        return self.price * self.quantity

    def __str__(self):

        return self.name
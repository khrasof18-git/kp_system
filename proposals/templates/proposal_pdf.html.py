<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">

    <style>

        body {
            font-family: Arial, sans-serif;
            padding: 30px;
        }

        h1 {
            color: #333;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }

        th, td {
            border: 1px solid #000;
            padding: 10px;
        }

        th {
            background-color: #f2f2f2;
        }

    </style>

</head>
<body>

    <h1>{{ proposal.title }}</h1>

    <p>
        <strong>Клиент:</strong>
        {{ proposal.client_name }}
    </p>

    <h2>Оборудование</h2>

    <table>

        <tr>
            <th>Название</th>
            <th>Количество</th>
            <th>Цена</th>
            <th>Total</th>
        </tr>

        {% for line in proposal.lines.all %}

            {% for node in line.nodes.all %}

                {% for equipment in node.equipments.all %}

                    <tr>
                        <td>{{ equipment.name }}</td>
                        <td>{{ equipment.quantity }}</td>
                        <td>{{ equipment.price }}</td>
                        <td>{{ equipment.total_price }}</td>
                    </tr>

                {% endfor %}

            {% endfor %}

        {% endfor %}

    </table>

    <h2>
        Общая стоимость:
        {{ proposal.calculate_total }}
    </h2>

</body>
</html>
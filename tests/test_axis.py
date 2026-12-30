from decimal import Decimal

import leather


class TestChart(leather.LeatherTestCase):
    def setUp(self):
        self.data = [
            (0, 3),
            (4, 5),
            (7, 9),
            (10, 4)
        ]

    def test_ticks(self):
        chart = leather.Chart()
        chart.add_dots(self.data)

        axis = leather.Axis(ticks=[-12, 0, 17, 44, 87, 99])
        chart.set_x_axis(axis)

        svg = self.render_chart(chart)

        self.assertTickLabels(svg, 'bottom', ['-12', '17', '44', '87', '99', '0'])

    def test_tick_formatter(self):
        chart = leather.Chart()
        chart.add_dots(self.data)

        def test_formatter(value, i, count):
            return '%i+' % (value * 10)

        axis = leather.Axis(tick_formatter=test_formatter)
        chart.set_x_axis(axis)

        svg = self.render_chart(chart)

        self.assertTickLabels(svg, 'bottom', ['25+', '50+', '75+', '100+', '0+'])

    def test_consistent_decimal_labels(self):
        chart = leather.Chart()
        chart.add_dots([(0, 0), (1, 1)])

        svg = self.render_chart(chart)

        for orient in ['bottom', 'left']:
            self.assertTickLabels(svg, orient, ['0.25', '0.50', '0.75', '1.00', '0.00'])

    def test_consistent_explicit_decimal_labels(self):
        chart = leather.Chart()
        chart.add_dots(self.data)
        chart.add_x_axis(ticks=[-1, Decimal('0.25'), 0.5, 1, 0])

        svg = self.render_chart(chart)

        self.assertTickLabels(svg, 'bottom', ['-1.00', '0.25', '0.50', '1.00', '0.00'])

    def test_decimal_formatter_preserves_values(self):
        chart = leather.Chart()
        chart.add_dots([(0, 0), (1, 1)])
        chart.add_x_axis(tick_formatter=lambda value, i, count: str(value))

        svg = self.render_chart(chart)

        self.assertTickLabels(svg, 'bottom', ['0.25', '0.5', '0.75', '1', '0'])

    def test_large_integer_and_numeric_string_ticks(self):
        chart = leather.Chart()
        chart.add_dots(self.data)
        chart.add_x_axis(ticks=[9007199254740993, '0.25', 0.5])

        svg = self.render_chart(chart)

        self.assertTickLabels(svg, 'bottom', ['9007199254740993.00', '0.25', '0.50'])

    def test_scientific_tick_labels_remain_concise(self):
        chart = leather.Chart()
        chart.add_dots(self.data)
        chart.add_x_axis(ticks=[Decimal('1E-100'), 1e100, 0])

        svg = self.render_chart(chart)

        self.assertTickLabels(svg, 'bottom', ['1E-100', '1e+100', '0'])

    def test_scale_tick_formatter_override(self):
        class CustomLinear(leather.Linear):
            def format_tick(self, value, i, count):
                return 'custom:%s' % value

        chart = leather.Chart()
        chart.add_dots([(0, 0), (1, 1)])
        chart.set_x_scale(CustomLinear(0, 1))

        svg = self.render_chart(chart)

        self.assertTickLabels(svg, 'bottom', ['custom:0.25', 'custom:0.5', 'custom:0.75', 'custom:1', 'custom:0'])

    def test_empty_tick_formatter(self):
        axis = leather.Axis()
        formatter = axis._get_tick_formatter(leather.Linear(0, 1), [])

        self.assertEqual(formatter(1, 0, 1), '1')

"""
Модуль формирования отчётов и выгрузки данных.
Задание 2: не менее 5 параметризованных запросов, выгрузка в CSV и PDF.
"""
import os
from datetime import datetime
from io import BytesIO

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from sqlalchemy import text

def _register_font():
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont("CyrFont", path))
                return "CyrFont"
            except Exception:
                continue
    return "Helvetica"  


FONT_NAME = _register_font()

def report_visits_by_weekday(db, date_from, date_to):
    query = text("""
        SELECT TO_CHAR(enter_time, 'Day') AS weekday,
               COUNT(*) AS visits,
               ROUND(AVG(EXTRACT(EPOCH FROM (exit_time - enter_time)) / 3600.0), 1) AS avg_hours
        FROM visit
        WHERE enter_time BETWEEN :date_from AND :date_to
        GROUP BY TO_CHAR(enter_time, 'Day')
        ORDER BY visits DESC
    """)
    rows = db.execute(query, {'date_from': date_from, 'date_to': date_to}).fetchall()
    return pd.DataFrame(rows, columns=['День недели', 'Посещений', 'Средн. часы'])


def report_class_fill(db, date_from, date_to, direction_id=None):
    query = text("""
        SELECT d.name AS direction,
               COUNT(DISTINCT sc.id) AS classes,
               ROUND(AVG(ce_count.cnt * 100.0 / sc.max_seats), 1) AS fill_percent
        FROM scheduled_class sc
        JOIN direction d ON sc.direction_id = d.id
        LEFT JOIN (
            SELECT class_id, COUNT(*) AS cnt
            FROM class_enrollment
            GROUP BY class_id
        ) ce_count ON sc.id = ce_count.class_id
        WHERE sc.start_time BETWEEN :date_from AND :date_to
          AND (:direction_id IS NULL OR d.id = :direction_id)
        GROUP BY d.name
        ORDER BY fill_percent DESC NULLS LAST
    """)
    rows = db.execute(query, {
        'date_from': date_from, 'date_to': date_to, 'direction_id': direction_id
    }).fetchall()
    return pd.DataFrame(rows, columns=['Направление', 'Занятий', 'Заполн. %'])


def report_trainer_load(db, date_from, date_to):
    query = text("""
        SELECT t.last_name, t.first_name,
               COUNT(DISTINCT sc.id) AS classes_count,
               COUNT(DISTINCT pt.id) AS personal_count
        FROM trainer t
        LEFT JOIN scheduled_class sc ON t.id = sc.trainer_id
            AND sc.start_time BETWEEN :date_from AND :date_to
        LEFT JOIN personal_training pt ON t.id = pt.trainer_id
            AND pt.start_time BETWEEN :date_from AND :date_to
        GROUP BY t.id, t.last_name, t.first_name
        ORDER BY classes_count DESC, personal_count DESC
    """)
    rows = db.execute(query, {'date_from': date_from, 'date_to': date_to}).fetchall()
    return pd.DataFrame(rows, columns=['Фамилия', 'Имя', 'Групповых', 'Персональных'])


def report_renewal_share(db, date_from, date_to):
    query = text("""
        WITH client_subs AS (
            SELECT client_id, COUNT(*) AS subs_count
            FROM subscription
            WHERE start_date BETWEEN :date_from AND :date_to
            GROUP BY client_id
            HAVING COUNT(*) > 1
        )
        SELECT
            (SELECT COUNT(*) FROM client_subs) AS renewed_clients,
            (SELECT COUNT(DISTINCT client_id) FROM subscription
             WHERE start_date BETWEEN :date_from AND :date_to) AS total_clients,
            ROUND(
                (SELECT COUNT(*) FROM client_subs) * 100.0 /
                NULLIF((SELECT COUNT(DISTINCT client_id) FROM subscription
                        WHERE start_date BETWEEN :date_from AND :date_to), 0), 1
            ) AS renewal_percent
    """)
    row = db.execute(query, {'date_from': date_from, 'date_to': date_to}).fetchone()
    return pd.DataFrame([row], columns=['Продлённых клиентов', 'Всего клиентов', 'Доля продлений, %'])


def report_revenue_by_type(db, date_from, date_to):
    query = text("""
        SELECT st.name AS type_name,
               COUNT(s.id) AS subscriptions_count,
               SUM(p.amount) AS total_revenue
        FROM subscription s
        JOIN subscription_type st ON s.type_id = st.id
        JOIN payment p ON s.payment_id = p.id
        WHERE s.start_date BETWEEN :date_from AND :date_to
        GROUP BY st.name
        ORDER BY total_revenue DESC
    """)
    rows = db.execute(query, {'date_from': date_from, 'date_to': date_to}).fetchall()
    return pd.DataFrame(rows, columns=['Тип абонемента', 'Количество', 'Выручка, руб.'])

def export_csv(df: pd.DataFrame, filename: str) -> str:
    """Сохраняет DataFrame в CSV (UTF-8 с BOM)."""
    path = os.path.join("reports", filename)
    os.makedirs("reports", exist_ok=True)
    df.to_csv(path, index=False, encoding='utf-8-sig')
    return path

def export_pdf(df: pd.DataFrame, filename: str, title: str,
               params: dict, user_name: str) -> str:
    """Сохраняет DataFrame в PDF с шапкой."""
    os.makedirs("reports", exist_ok=True)
    path = os.path.join("reports", filename)

    doc = SimpleDocTemplate(path, pagesize=landscape(A4),
                            leftMargin=15 * mm, rightMargin=15 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleCyr', parent=styles['Title'],
                                 fontName=FONT_NAME, fontSize=14)
    normal_style = ParagraphStyle('NormalCyr', parent=styles['Normal'],
                                  fontName=FONT_NAME, fontSize=10)

    story = []
    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 6 * mm))

    params_text = "; ".join(f"{k}: {v}" for k, v in params.items())
    story.append(Paragraph(f"Параметры: {params_text}", normal_style))
    story.append(Paragraph(
        f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}", normal_style))
    story.append(Paragraph(f"Сформировал: {user_name}", normal_style))
    story.append(Spacer(1, 4 * mm))

    data = [list(df.columns)] + df.astype(str).values.tolist()
    table = Table(data)
    table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(table)

    doc.build(story)
    return path
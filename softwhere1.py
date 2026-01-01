import sqlite3
import streamlit as st

# الاتصال بقاعدة البيانات (إنشاء قاعدة بيانات جديدة)
conn = sqlite3.connect('hotel_booking_system.db')
cursor = conn.cursor()

# إنشاء جدول للفنادق
cursor.execute('''CREATE TABLE IF NOT EXISTS hotels (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    location TEXT,
                    available_rooms INTEGER,
                    price_per_night REAL
                )''')

# إنشاء جدول للحجوزات
cursor.execute('''CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hotel_id INTEGER,
                    customer_name TEXT,
                    check_in_date TEXT,
                    check_out_date TEXT,
                    number_of_rooms INTEGER,
                    total_amount REAL,
                    FOREIGN KEY(hotel_id) REFERENCES hotels(id)
                )''')

# حفظ التغييرات
conn.commit()

# واجهة المستخدم باستخدام Streamlit
st.title('نظام إدارة حجوزات الفنادق')

# إضافة فندق جديد
st.header('إضافة فندق جديد')
hotel_name = st.text_input('اسم الفندق')
hotel_location = st.text_input('موقع الفندق')
available_rooms = st.number_input('عدد الغرف المتاحة', min_value=1)
price_per_night = st.number_input('سعر الليلة', min_value=0.0, step=0.01)

if st.button('إضافة فندق'):
    cursor.execute("INSERT INTO hotels (name, location, available_rooms, price_per_night) VALUES (?, ?, ?, ?)",
                   (hotel_name, hotel_location, available_rooms, price_per_night))
    conn.commit()
    st.success(f'تم إضافة الفندق: {hotel_name}')

# إضافة حجز جديد
st.header('إضافة حجز جديد')
customer_name = st.text_input('اسم العميل')
hotel_id = st.number_input('رقم الفندق', min_value=1)
check_in_date = st.date_input('تاريخ الوصول')
check_out_date = st.date_input('تاريخ المغادرة')
number_of_rooms = st.number_input('عدد الغرف المطلوبة', min_value=1)

# حساب المبلغ الإجمالي
if hotel_id and number_of_rooms:
    cursor.execute("SELECT price_per_night FROM hotels WHERE id = ?", (hotel_id,))
    price = cursor.fetchone()
    if price:
        total_amount = price[0] * number_of_rooms * (check_out_date - check_in_date).days
        st.write(f"المبلغ الإجمالي: {total_amount} ريال")

if st.button('إضافة حجز'):
    cursor.execute("INSERT INTO bookings (hotel_id, customer_name, check_in_date, check_out_date, number_of_rooms, total_amount) VALUES (?, ?, ?, ?, ?, ?)",
                   (hotel_id, customer_name, str(check_in_date), str(check_out_date), number_of_rooms, total_amount))
    conn.commit()
    st.success(f'تم إضافة الحجز للعميل: {customer_name}')

# عرض الحجوزات: اسم العميل وتاريخ الحجز
st.header('عرض الحجوزات')
cursor.execute("SELECT customer_name, check_in_date FROM bookings")
bookings = cursor.fetchall()

if bookings:
    for booking in bookings:
        st.write(f"اسم العميل: {booking[0]}, تاريخ الحجز: {booking[1]}")
else:
    st.write("لا توجد حجوزات حالياً.")

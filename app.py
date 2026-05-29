import streamlit as st
import pandas as pd
import os
from datetime import datetime

# ====================================
# إعدادات الصفحة
# ====================================
st.set_page_config(
    page_title="⚽ إدارة الأكاديمية",
    layout="wide"
)

# ====================================
# تحسين الشكل
# ====================================
st.markdown("""
<style>

.main {
    background-color: #f5f7fa;
}

.stButton > button {
    background-color: green;
    color: white;
    border-radius: 10px;
    height: 45px;
    width: 100%;
    border: none;
    font-size: 16px;
}

.stButton > button:hover {
    background-color: darkgreen;
    color: white;
}

</style>
""", unsafe_allow_html=True)

# ====================================
# أسماء الملفات
# ====================================
PLAYERS_FILE = "players.csv"
ATTENDANCE_FILE = "attendance.csv"
COACHES_FILE = "coaches.csv"
MONEY_FILE = "money.csv"
PERFORMANCE_FILE = "performance.csv"

# ====================================
# دالة الحفظ
# ====================================
def save_data(file_name, data):

    df = pd.DataFrame([data])

    df.to_csv(
        file_name,
        mode='a',
        header=not os.path.exists(file_name),
        index=False,
        encoding='utf-8-sig'
    )

# ====================================
# القائمة الجانبية
# ====================================
st.sidebar.title("🧭 لوحة التحكم")

if st.sidebar.button("⚠️ تصفير البيانات"):

    files = [
        PLAYERS_FILE,
        ATTENDANCE_FILE,
        COACHES_FILE,
        MONEY_FILE,
        PERFORMANCE_FILE
    ]

    for file in files:
        if os.path.exists(file):
            os.remove(file)

    st.success("تم حذف البيانات")
    st.rerun()

menu = st.sidebar.radio(
    "القائمة",
    [
        "الرئيسية",
        "تسجيل لاعب",
        "حضور اللاعبين",
        "حضور المدربين",
        "الحسابات",
        "تحليل الأداء"
    ]
)

# ====================================
# الرئيسية
# ====================================
if menu == "الرئيسية":

    st.title("⚽ نظام إدارة الأكاديمية")

    col1, col2, col3 = st.columns(3)

    if os.path.exists(PLAYERS_FILE):

        players_df = pd.read_csv(PLAYERS_FILE)

        total_players = len(players_df)

        total_paid = players_df["المدفوع"].sum()

        total_remaining = players_df["المتبقي"].sum()

        col1.metric("إجمالي اللاعبين", total_players)

        col2.metric(
            "إجمالي التحصيلات",
            f"{total_paid} ج.م"
        )

        col3.metric(
            "إجمالي المتبقي",
            f"{total_remaining} ج.م"
        )

        # الاشتراكات المنتهية
        try:

            players_df["نهاية الاشتراك"] = pd.to_datetime(
                players_df["نهاية الاشتراك"]
            )

            expired = players_df[
                players_df["نهاية الاشتراك"]
                < pd.Timestamp.today()
            ]

            st.markdown("---")

            if len(expired) > 0:

                st.warning(
                    f"⚠️ يوجد {len(expired)} اشتراك منتهي"
                )

                st.dataframe(expired)

            else:

                st.success("✅ لا توجد اشتراكات منتهية")

        except:
            pass

    else:

        col1.metric("إجمالي اللاعبين", 0)
        col2.metric("إجمالي التحصيلات", "0")
        col3.metric("إجمالي المتبقي", "0")

# ====================================
# تسجيل لاعب
# ====================================
elif menu == "تسجيل لاعب":

    st.header("👤 تسجيل لاعب")

    with st.form("player_form", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:

            name = st.text_input("اسم اللاعب")

            age = st.number_input(
                "السن",
                min_value=4,
                max_value=40
            )

            position = st.selectbox(
                "المركز",
                [
                    "حارس",
                    "مدافع",
                    "وسط",
                    "هجوم"
                ]
            )

        with col2:

            paid = st.number_input(
                "المدفوع",
                min_value=0
            )

            remaining = st.number_input(
                "المتبقي",
                min_value=0
            )

            start_date = st.date_input(
                "بداية الاشتراك"
            )

            end_date = st.date_input(
                "نهاية الاشتراك"
            )

        submit = st.form_submit_button(
            "💾 حفظ اللاعب"
        )

        if submit:

            if name.strip() == "":

                st.error("يرجى إدخال اسم اللاعب")

            else:

                save_data(PLAYERS_FILE, {

                    "الاسم": name,
                    "السن": age,
                    "المركز": position,
                    "المدفوع": paid,
                    "المتبقي": remaining,
                    "بداية الاشتراك": start_date,
                    "نهاية الاشتراك": end_date

                })

                st.success("✅ تم الحفظ")

    st.markdown("---")

    if os.path.exists(PLAYERS_FILE):

        st.subheader("📋 قائمة اللاعبين")

        df = pd.read_csv(PLAYERS_FILE)

        search = st.text_input("🔍 بحث")

        if search:

            df = df[
                df["الاسم"]
                .astype(str)
                .str.contains(search)
            ]

        st.dataframe(df, use_container_width=True)

# ====================================
# حضور اللاعبين
# ====================================
elif menu == "حضور اللاعبين":

    st.header("⚽ حضور اللاعبين")

    if os.path.exists(PLAYERS_FILE):

        players_df = pd.read_csv(PLAYERS_FILE)

        players = players_df["الاسم"].tolist()

        with st.form(
            "attendance_form",
            clear_on_submit=True
        ):

            player = st.selectbox(
                "اختر اللاعب",
                players
            )

            status = st.selectbox(
                "الحالة",
                ["حضور", "غياب"]
            )

            submit = st.form_submit_button(
                "📌 تسجيل"
            )

            if submit:

                save_data(ATTENDANCE_FILE, {

                    "الاسم": player,
                    "الحالة": status,
                    "التاريخ": str(
                        datetime.now().date()
                    )

                })

                st.success("✅ تم التسجيل")

        if os.path.exists(ATTENDANCE_FILE):

            st.dataframe(
                pd.read_csv(ATTENDANCE_FILE),
                use_container_width=True
            )

    else:

        st.error("❌ سجل لاعبين أولاً")

# ====================================
# حضور المدربين
# ====================================
elif menu == "حضور المدربين":

    st.header("📋 حضور المدربين")

    with st.form(
        "coach_form",
        clear_on_submit=True
    ):

        coach_name = st.text_input(
            "اسم المدرب"
        )

        coach_status = st.selectbox(
            "الحالة",
            ["حضور", "غياب"]
        )

        submit = st.form_submit_button(
            "📌 تسجيل"
        )

        if submit:

            if coach_name.strip() == "":

                st.error("❌ أدخل اسم المدرب")

            else:

                save_data(COACHES_FILE, {

                    "الاسم": coach_name,
                    "الحالة": coach_status,
                    "التاريخ": str(
                        datetime.now().date()
                    ),

                    "الوقت": datetime.now().strftime(
                        "%H:%M"
                    )

                })

                st.success("✅ تم التسجيل")

    if os.path.exists(COACHES_FILE):

        st.dataframe(
            pd.read_csv(COACHES_FILE),
            use_container_width=True
        )

# ====================================
# الحسابات
# ====================================
elif menu == "الحسابات":

    st.header("💰 الحسابات")

    # ==========================
    # تسجيل مصروف
    # ==========================
    with st.expander("➕ تسجيل مصروف"):

        with st.form(
            "expense_form",
            clear_on_submit=True
        ):

            expense_type = st.selectbox(
                "نوع المصروف",
                [
                    "إيجار ملعب",
                    "أدوات",
                    "مرتب مدرب",
                    "أخرى"
                ]
            )

            expense_name = st.text_input(
                "اسم المستفيد"
            )

            expense_amount = st.number_input(
                "المبلغ",
                min_value=0
            )

            submit = st.form_submit_button(
                "💾 حفظ"
            )

            if submit:

                save_data(MONEY_FILE, {

                    "البند": expense_type,
                    "الاسم": expense_name,
                    "المبلغ": expense_amount,
                    "التاريخ": str(
                        datetime.now().date()
                    )

                })

                st.success("✅ تم تسجيل المصروف")

    st.markdown("---")

    # ==========================
    # حساب رواتب المدربين
    # ==========================
    st.subheader("💵 حساب راتب المدرب")

    if os.path.exists(COACHES_FILE):

        coaches_df = pd.read_csv(COACHES_FILE)

        attendance_counts = coaches_df[
            coaches_df['الحالة'] == 'حضور'
        ]['الاسم'].value_counts()

        if len(attendance_counts) > 0:

            selected_coach = st.selectbox(
                "اختر المدرب",
                attendance_counts.index.tolist()
            )

            monthly_salary = st.number_input(
                "المرتب الشهري",
                min_value=0
            )

            total_sessions = st.number_input(
                "عدد التمرينات المطلوبة",
                min_value=1
            )

            attended = attendance_counts[
                selected_coach
            ]

            absent = total_sessions - attended

            if absent < 0:
                absent = 0

            session_price = (
                monthly_salary
                / total_sessions
            )

            deduction = absent * session_price

            final_salary = (
                monthly_salary
                - deduction
            )

            st.info(
                f"✅ حضر: {attended} تمرين"
            )

            st.warning(
                f"❌ غاب: {absent} تمرين"
            )

            st.error(
                f"💸 الخصومات: {deduction:.2f} جنيه"
            )

            st.success(
                f"💰 صافي المرتب: {final_salary:.2f} جنيه"
            )

            if st.button(
                "✅ اعتماد الراتب"
            ):

                save_data(MONEY_FILE, {

                    "البند": "مرتب مدرب",
                    "الاسم": selected_coach,
                    "المبلغ": final_salary,
                    "التاريخ": str(
                        datetime.now().date()
                    )

                })

                st.success(
                    "✅ تم تسجيل الراتب"
                )

    # ==========================
    # عرض الحسابات
    # ==========================
    if os.path.exists(MONEY_FILE):

        st.markdown("---")

        st.subheader("📊 سجل الحسابات")

        money_df = pd.read_csv(MONEY_FILE)

        st.dataframe(
            money_df,
            use_container_width=True
        )

        total = money_df["المبلغ"].sum()

        st.error(
            f"💸 إجمالي المصروفات: {total} جنيه"
        )

# ====================================
# تحليل الأداء
# ====================================
elif menu == "تحليل الأداء":

    st.header("📊 تحليل أداء اللاعب")

    if os.path.exists(PLAYERS_FILE):

        players_df = pd.read_csv(PLAYERS_FILE)

        player = st.selectbox(
            "اختر اللاعب",
            players_df["الاسم"]
        )

        position = players_df[
            players_df["الاسم"] == player
        ]["المركز"].values[0]

        st.info(f"المركز: {position}")

        # =====================
        # الحارس
        # =====================
        if position == "حارس":

            reflex = st.slider(
                "رد الفعل",
                0,
                10
            )

            handling = st.slider(
                "مسك الكرة",
                0,
                10
            )

            positioning = st.slider(
                "التمركز",
                0,
                10
            )

            avg = (
                reflex +
                handling +
                positioning
            ) / 3

        # =====================
        # المدافع
        # =====================
        elif position == "مدافع":

            tackling = st.slider(
                "الافتكاك",
                0,
                10
            )

            marking = st.slider(
                "الرقابة",
                0,
                10
            )

            strength = st.slider(
                "القوة البدنية",
                0,
                10
            )

            avg = (
                tackling +
                marking +
                strength
            ) / 3

        # =====================
        # الوسط
        # =====================
        elif position == "وسط":

            passing = st.slider(
                "التمرير",
                0,
                10
            )

            vision = st.slider(
                "الرؤية",
                0,
                10
            )

            control = st.slider(
                "التحكم",
                0,
                10
            )

            avg = (
                passing +
                vision +
                control
            ) / 3

        # =====================
        # الهجوم
        # =====================
        else:

            finishing = st.slider(
                "إنهاء الهجمة",
                0,
                10
            )

            movement = st.slider(
                "التحرك بدون كرة",
                0,
                10
            )

            speed = st.slider(
                "السرعة",
                0,
                10
            )

            avg = (
                finishing +
                movement +
                speed
            ) / 3

        st.markdown("---")

        st.subheader(
            f"⭐ التقييم النهائي: {avg:.1f}/10"
        )

        if avg >= 8:

            level = "ممتاز"

            st.success("🔥 ممتاز")

        elif avg >= 6:

            level = "جيد جدًا"

            st.info("👍 جيد جدًا")

        elif avg >= 4:

            level = "جيد"

            st.warning("🙂 جيد")

        else:

            level = "ضعيف"

            st.error("❌ يحتاج تطوير")

        if st.button("💾 حفظ التقييم"):

            save_data(PERFORMANCE_FILE, {

                "اللاعب": player,
                "المركز": position,
                "التقييم": round(avg, 1),
                "المستوى": level,
                "التاريخ": str(
                    datetime.now().date()
                )

            })

            st.success(
                "✅ تم حفظ التقييم"
            )

        if os.path.exists(PERFORMANCE_FILE):

            st.markdown("---")

            st.subheader(
                "📋 سجل تقييمات اللاعبين"
            )

            performance_df = pd.read_csv(
                PERFORMANCE_FILE
            )

            st.dataframe(
                performance_df,
                use_container_width=True
            )

    else:

        st.error(
            "❌ لا يوجد لاعبين"
        )
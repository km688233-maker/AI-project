import time                     # لحساب الزمن
import csv                      # لكتابة النتائج في ملف CSV
import multiprocessing as mp    # لتشغيل كل خوارزمية في process مستقل (مهم للتوقيت والـ timeout)

# استيراد الخوارزميات
from bt import backtracking
from fc import forward_checking
from mac import mac

# كلاس يحسب عدد فحوصات القيود
from counter import Counter


# =========================================================
# دوال تشغيل الخوارزميات
# كل دالة:
# - تبني assignment و domains
# - تشغّل الخوارزمية
# - تحسب الوقت
# - تعيد الوقت + عدد الـ checks
# =========================================================

def run_bt(N, return_dict):
    # assignment: كل صف له قيمة عمود، -1 يعني غير معيّن
    assignment = [-1] * N

    # domains: لكل صف كل الأعمدة الممكنة
    domains = {i: set(range(N)) for i in range(N)}

    # عداد فحوص القيود
    counter = Counter()

    # بدء حساب الزمن
    start = time.perf_counter()

    # تشغيل Backtracking
    backtracking(assignment, domains, N, counter)

    # نهاية الزمن
    end = time.perf_counter()

    # تخزين النتائج في dict مشترك بين الـ processes
    return_dict["time"] = end - start
    return_dict["checks"] = counter.checks


def run_fc(N, return_dict):
    assignment = [-1] * N
    domains = {i: set(range(N)) for i in range(N)}
    counter = Counter()

    start = time.perf_counter()

    # تشغيل Forward Checking
    forward_checking(assignment, domains, N, counter)

    end = time.perf_counter()

    return_dict["time"] = end - start
    return_dict["checks"] = counter.checks


def run_mac(N, return_dict):
    assignment = [-1] * N
    domains = {i: set(range(N)) for i in range(N)}
    counter = Counter()

    start = time.perf_counter()

    # تشغيل MAC (Backtracking + AC3)
    mac(assignment, domains, N, counter)

    end = time.perf_counter()

    return_dict["time"] = end - start
    return_dict["checks"] = counter.checks


# =========================================================
# دالة عامة تشغّل أي خوارزمية مع timeout
# الفكرة:
# - تشغّل الخوارزمية في process منفصل
# - تنتظر مدة محددة
# - إذا ما خلصت → نوقفها بالقوة
# =========================================================

def run_with_timeout(algorithm_name, target_func, N, timeout):
    # Manager يسمح لنا نشارك data بين process الأب والابن
    manager = mp.Manager()
    return_dict = manager.dict()

    # إنشاء process جديد يشغّل الخوارزمية
    process = mp.Process(
        target=target_func,     # الدالة (BT أو FC أو MAC)
        args=(N, return_dict)   # المعاملات
    )

    # تشغيل العملية
    process.start()

    # انتظارها إلى حد أقصى timeout ثانية
    process.join(timeout)

    # إذا ما انتهت خلال المهلة
    if process.is_alive():
        # نوقفها بالقوة
        process.terminate()
        process.join()

        # نسجّل أن الخوارزمية تجاوزت الزمن
        return {
            "Algorithm": algorithm_name,
            "N": N,
            "Time": "TIMEOUT",
            "Checks": "TIMEOUT"
        }

    # إذا انتهت طبيعي
    return {
        "Algorithm": algorithm_name,
        "N": N,
        "Time": round(return_dict["time"], 5),
        "Checks": return_dict["checks"]
    }


# =========================================================
# الجزء الرئيسي للتجارب
# =========================================================

if __name__ == "__main__":

    # القيم المطلوبة للمقارنة
    Ns = [4, 8, 16, 32, 64]

    # مهلة الإيقاف (20 دقيقة)
    TIMEOUT_SECONDS = 20 * 60

    # قائمة الخوارزميات اللي بنجربها
    experiments = [
        ("BT", run_bt),
        ("FC", run_fc),
        ("MAC", run_mac),
    ]

    results = []

    # تشغيل كل خوارزمية لكل قيمة N
    for N in Ns:
        for name, func in experiments:
            print(f"Running {name} with N = {N} ...")

            # تشغيل الخوارزمية مع timeout
            result = run_with_timeout(name, func, N, TIMEOUT_SECONDS)

            # تخزين النتيجة
            results.append(result)

            print(result)

    # =====================================================
    # حفظ النتائج في ملف CSV
    # =====================================================

    with open("results.csv", mode="w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["Algorithm", "N", "Time", "Checks"]
        )

        # كتابة رؤوس الأعمدة
        writer.writeheader()

        # كتابة كل النتائج
        writer.writerows(results)


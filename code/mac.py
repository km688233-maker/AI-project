from collections import deque
from heuristics import select_mrv_variable, order_lcv_values

def revise(Xi, Xj, domains, counter):
    removed_values = []
    # يجب أخذ نسخة من القائمة لأننا سنحذف منها أثناء الدوران
    for x in list(domains[Xi]):
        counter.checks += 1
        
        # هل توجد أي قيمة y في Xj تحقق الشروط مع x؟
        has_support = False
        for y in domains[Xj]:
            if x != y and abs(x - y) != abs(Xi - Xj):
                has_support = True
                break
        
        if not has_support:
            domains[Xi].remove(x)
            removed_values.append(x)
            
    return removed_values

def ac3(domains, N, counter, queue):
    # قائمة لتخزين كل ما تم حذفه لاستعادته لاحقاً في حالة التراجع
    inference_removals = [] 

    while queue:
        Xi, Xj = queue.popleft()
        
        removed = revise(Xi, Xj, domains, counter)
        
        if removed:
            # نسجل ما تم حذفه (المتغير، والقيمة)
            for val in removed:
                inference_removals.append((Xi, val))
            
            if not domains[Xi]:
                return False, inference_removals
            
            # إذا تغير دومين Xi، يجب إعادة فحص جيرانه
            for Xk in range(N):
                if Xk != Xi and Xk != Xj:
                    queue.append((Xk, Xi))
                    
    return True, inference_removals

def mac(assignment, domains, N, counter):
    if -1 not in assignment:
        return True

    row = select_mrv_variable(domains, assignment)
    original_domain = list(domains[row]) # نحتفظ بنسخة بسيطة لدومين المتغير الحالي فقط

    for col in order_lcv_values(row, domains, assignment):
        assignment[row] = col
        
        # تقييد الدومين مؤقتاً بالقيمة المختارة فقط
        domains[row] = {col}
        
        # نجهز الكيو للجيران فقط (لأننا غيرنا row فقط)
        queue = deque()
        for neighbor in range(N):
            if neighbor != row and assignment[neighbor] == -1:
                queue.append((neighbor, row))
        
        # نشغل AC3 ونستقبل نتيجة النجاح وقائمة المحذوفات
        success, removals = ac3(domains, N, counter, queue)

        if success:
            if mac(assignment, domains, N, counter):
                return True

        # --- مرحلة التراجع (Restoration) ---
        # 1. إعادة القيم التي حذفها AC3
        for var, val in removals:
            domains[var].add(val)
        
        # 2. إعادة دومين المتغير الحالي كما كان
        domains[row] = set(original_domain)
        assignment[row] = -1

    return False
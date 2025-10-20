#====================================================================================================
# START - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================

# THIS SECTION CONTAINS CRITICAL TESTING INSTRUCTIONS FOR BOTH AGENTS
# BOTH MAIN_AGENT AND TESTING_AGENT MUST PRESERVE THIS ENTIRE BLOCK

# Communication Protocol:
# If the `testing_agent` is available, main agent should delegate all testing tasks to it.
#
# You have access to a file called `test_result.md`. This file contains the complete testing state
# and history, and is the primary means of communication between main and the testing agent.
#
# Main and testing agents must follow this exact format to maintain testing data. 
# The testing data must be entered in yaml format Below is the data structure:
# 
## user_problem_statement: {problem_statement}
## backend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.py"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## frontend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.js"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## metadata:
##   created_by: "main_agent"
##   version: "1.0"
##   test_sequence: 0
##   run_ui: false
##
## test_plan:
##   current_focus:
##     - "Task name 1"
##     - "Task name 2"
##   stuck_tasks:
##     - "Task name with persistent issues"
##   test_all: false
##   test_priority: "high_first"  # or "sequential" or "stuck_first"
##
## agent_communication:
##     -agent: "main"  # or "testing" or "user"
##     -message: "Communication message between agents"

# Protocol Guidelines for Main agent
#
# 1. Update Test Result File Before Testing:
#    - Main agent must always update the `test_result.md` file before calling the testing agent
#    - Add implementation details to the status_history
#    - Set `needs_retesting` to true for tasks that need testing
#    - Update the `test_plan` section to guide testing priorities
#    - Add a message to `agent_communication` explaining what you've done
#
# 2. Incorporate User Feedback:
#    - When a user provides feedback that something is or isn't working, add this information to the relevant task's status_history
#    - Update the working status based on user feedback
#    - If a user reports an issue with a task that was marked as working, increment the stuck_count
#    - Whenever user reports issue in the app, if we have testing agent and task_result.md file so find the appropriate task for that and append in status_history of that task to contain the user concern and problem as well 
#
# 3. Track Stuck Tasks:
#    - Monitor which tasks have high stuck_count values or where you are fixing same issue again and again, analyze that when you read task_result.md
#    - For persistent issues, use websearch tool to find solutions
#    - Pay special attention to tasks in the stuck_tasks list
#    - When you fix an issue with a stuck task, don't reset the stuck_count until the testing agent confirms it's working
#
# 4. Provide Context to Testing Agent:
#    - When calling the testing agent, provide clear instructions about:
#      - Which tasks need testing (reference the test_plan)
#      - Any authentication details or configuration needed
#      - Specific test scenarios to focus on
#      - Any known issues or edge cases to verify
#
# 5. Call the testing agent with specific instructions referring to test_result.md
#
# IMPORTANT: Main agent must ALWAYS update test_result.md BEFORE calling the testing agent, as it relies on this file to understand what to test next.

#====================================================================================================
# END - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================



#====================================================================================================
# Testing Data - Main Agent and testing sub agent both should log testing data below this section
#====================================================================================================

user_problem_statement: "اختبار شامل لجميع ميزات المنصة قبل النشر: حذف المنشورات، تصميم مثل سلة، أنواع المنشورات، فتح الروابط، المشاركة، التعليقات، التفاعلات، حماية المنشورات"

backend:
  - task: "Delete Post Endpoint"
    implemented: true
    working: true
    file: "/app/backend/server.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
      - working: "NA"
        agent: "main"
        comment: "تم إضافة endpoint DELETE /api/posts/{post_id} مع التفويضات المناسبة. الـ endpoint يحذف المنشور وجميع المرفقات والتعليقات والتفاعلات المرتبطة به. يتحقق من أن المستخدم هو صاحب المنشور أو أدمن قبل السماح بالحذف."
      - working: true
        agent: "testing"
        comment: "تم اختبار DELETE /api/posts/{post_id} بنجاح. جميع السيناريوهات تعمل بشكل صحيح: (1) رفض حذف منشور غير موجود (404)، (2) رفض الحذف بدون توثيق (403)، (3) رفض حذف منشور مستخدم آخر (403)، (4) endpoint موجود ويعمل، (5) رسائل الخطأ صحيحة، (6) التفويضات تعمل بشكل صحيح. الـ endpoint يتبع منطق التفويض المطلوب: المستخدم يحذف منشوراته فقط والأدمن يحذف أي منشور."

frontend:
  - task: "Delete Button in PostDetail"
    implemented: true
    working: "NA"
    file: "/app/frontend/src/pages/PostDetail.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: true
    status_history:
      - working: "NA"
        agent: "main"
        comment: "تم إضافة زر حذف في صفحة تفاصيل المنشور. يظهر الزر فقط لصاحب المنشور أو الأدمن. يتضمن تأكيد قبل الحذف."

  - task: "Posts Management in Admin Dashboard"
    implemented: true
    working: "NA"
    file: "/app/frontend/src/pages/AdminDashboard.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: true
    status_history:
      - working: "NA"
        agent: "main"
        comment: "تم إضافة tab جديد للمنشورات في لوحة التحكم. يعرض جدول بجميع المنشورات مع معلومات (العنوان، الكاتب، التاريخ، المشاهدات، التعليقات) وزر حذف لكل منشور."

metadata:
  created_by: "main_agent"
  version: "1.0"
  test_sequence: 1
  run_ui: false

test_plan:
  current_focus:
    - "Delete Post Endpoint"
    - "Delete Button in PostDetail"
    - "Posts Management in Admin Dashboard"
  stuck_tasks: []
  test_all: true
  test_priority: "high_first"

agent_communication:
  - agent: "main"
    message: "تم تنفيذ ميزة حذف المنشورات بالكامل في Backend و Frontend. Backend يحذف المنشور مع جميع البيانات المرتبطة (مرفقات من filesystem و MongoDB، تعليقات، تفاعلات). Frontend يعرض زر الحذف في صفحة المنشور ولوحة تحكم الأدمن. Backend tested ✅"
  - agent: "main"
    message: "تم إعادة تصميم HomeFeed بالكامل ليكون مشابهاً لمجتمع سلة. التحسينات تشمل: قائمة جانبية منظمة، عرض منشورات احترافي بدون تكرار، تصميم نظيف وألوان teal/gray، tabs للفلترة، search bar، عرض reactions وstatistics بشكل أفضل."
  - agent: "testing"
    message: "تم اختبار Backend بنجاح. DELETE /api/posts/{post_id} يعمل بشكل مثالي مع جميع السيناريوهات المطلوبة. التفويضات صحيحة، رسائل الخطأ واضحة، والـ endpoint يتبع المعايير الأمنية. Backend جاهز للإنتاج. يُنصح بإجراء اختبار Frontend للتأكد من التكامل الكامل."
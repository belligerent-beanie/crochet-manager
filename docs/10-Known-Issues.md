# 🐛 Known Issues

**Last Updated:** August 1, 2026  
**Version:** 1.0.0

---

## 🔴 Critical Issues

**None** - All critical issues resolved before MVP launch.

---

## 🟡 High Priority Limitations

### 1. No Edit Functionality
**Affected:** Projects, Yarns  
**Impact:** Users cannot modify items after creation  
**Workaround:** Delete and recreate (when delete is implemented)  
**Planned Fix:** v1.1.0 (September 2026)

### 2. No Delete Functionality  
**Affected:** Projects, Yarns  
**Impact:** Users cannot remove unwanted items  
**Workaround:** None currently  
**Planned Fix:** v1.1.0 (September 2026)

---

## 🟢 Medium Priority Limitations

### 3. Long Session Expiration
**Details:** Sessions last 30 days  
**Security Concern:** Shared computers remain logged in  
**Workaround:** Manual logout  
**Planned Fix:** v1.1.0 - Reduce to 7 days + "Remember Me" option

### 4. No Search or Filter
**Affected:** Yarns, Projects lists  
**Impact:** Difficult to find items in large collections  
**Workaround:** Browser search (Ctrl+F)  
**Planned Fix:** v1.1.0

### 5. No Pagination
**Affected:** All list views  
**Impact:** Slow loading with 100+ items  
**Workaround:** None  
**Planned Fix:** v1.2.0

### 6. No Project-Yarn Linking
**Details:** Can't track which yarns are used in which projects  
**Impact:** Manual tracking required  
**Workaround:** Use project description field  
**Planned Fix:** v1.1.0

---

## ⚪ Low Priority Issues

### 7. Dark Mode Toggle Not Visible on Mobile
**Details:** Moon icon may be hidden on small screens  
**Impact:** Mobile users can't easily toggle dark mode  
**Workaround:** Use desktop or set during signup  
**Planned Fix:** v1.2.0 - Responsive design improvement

### 8. CSV Import Doesn't Show Preview
**Details:** Files are imported without preview  
**Impact:** Users can't verify before import  
**Workaround:** Review CSV in spreadsheet app first  
**Planned Fix:** v1.2.0

### 9. No Undo for CSV Import
**Details:** Bulk imports can't be reversed  
**Impact:** Mistakes require manual cleanup  
**Workaround:** Export before importing  
**Planned Fix:** v1.2.0

### 10. Project Slug Collisions
**Details:** Projects with same name get number suffix  
**Example:** "Scarf" → "scarf", "scarf-2", "scarf-3"  
**Impact:** URLs may look odd  
**Workaround:** Use unique project names  
**Planned Fix:** No fix needed - working as designed

---

## 🔧 Technical Debt

### Database Migration System
**Issue:** No formal migration system  
**Impact:** Schema changes require manual SQL  
**Planned:** Alembic integration in v1.2.0

### No Automated Backups
**Issue:** Users must manually export data  
**Impact:** Risk of data loss  
**Planned:** Automated backup feature in v1.3.0

### Limited Error Logging
**Issue:** Errors only printed to console  
**Impact:** Difficult to diagnose production issues  
**Planned:** Proper logging system in v1.1.0

---

## 🚫 Will Not Fix

### IE11 Support
**Reason:** Internet Explorer is deprecated  
**Alternative:** Use modern browser (Chrome, Firefox, Safari, Edge)

### Offline Mode
**Reason:** Requires significant architecture changes  
**Alternative:** PWA in v2.0.0

---

## 📊 Issue Summary

| Priority | Count | % of Total |
|----------|-------|------------|
| 🔴 Critical | 0 | 0% |
| 🟡 High | 2 | 20% |
| 🟢 Medium | 4 | 40% |
| ⚪ Low | 4 | 40% |
| **Total** | **10** | **100%** |

---

## 📝 Reporting New Issues

If you discover a bug:
1. Check this document to see if it's known
2. Check the roadmap (`08-Roadmap.md`)
3. Document: What happened, Expected behavior, Steps to reproduce
4. Include: Browser, OS, Error messages

---

**Last Updated:** August 1, 2026  
**Next Review:** September 1, 2026

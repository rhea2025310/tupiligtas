# LIGTAS TUPI - Use Case Matrix

## 📋 Overview
This document outlines all use cases for the Ligtas Tupi Community Issue Monitoring System, categorized by user roles and functional areas.

## 👥 User Roles

| Role | Description | Access Level |
|------|-------------|--------------|
| **Citizen** | General public/residents of Tupi | Public access |
| **Administrator** | Municipal government staff | Administrative access |
| **System** | Automated processes | Backend access |

---

## 🚨 Citizen Use Cases

### UC-01: Incident Reporting
| ID | UC-01: Submit Incident Report |
|----|-----------------------------|
| **Actor** | Citizen |
| **Description** | Submit new incident reports through the web interface |
| **Preconditions** | - Citizen has internet access<br>- Citizen is on the main page |
| **Main Flow** | 1. Citizen clicks "Report Incident" button<br>2. System displays reporting modal<br>3. Citizen pins location on map<br>4. Citizen selects barangay and purok<br>5. Citizen enters incident description<br>6. Citizen provides contact information<br>7. (Optional) Citizen uploads image<br>8. Citizen clicks "Submit Report"<br>9. System processes with AI classification<br>10. System generates tracking ID<br>11. System displays success message |
| **Postconditions** | - Report is saved in database<br>- Tracking ID is generated<br>- AI classification is completed<br>- Notification is sent to relevant department |
| **Alternative Flows** | - 8a: Invalid data - System shows validation errors<br>- 9a: AI processing fails - System uses default classification<br>- 10a: Duplicate tracking ID - System regenerates |
| **Business Rules** | - Location must be within Tupi boundaries<br>- Description is required<br>- Contact information is mandatory<br>- Image size max 16MB |

### UC-02: Report Tracking
| ID | UC-02: Track Report Status |
|----|---------------------------|
| **Actor** | Citizen |
| **Description** | Track existing report status using tracking ID or email |
| **Preconditions** | - Citizen has a tracking ID or registered email |
| **Main Flow** | 1. Citizen clicks "Track Report" button<br>2. System displays tracking modal<br>3. Citizen enters tracking ID OR email<br>4. System searches for matching reports<br>5. System displays report details and status<br>6. Citizen can view messages and updates |
| **Postconditions** | - Report status is displayed<br>- Communication history is shown |
| **Alternative Flows** | - 4a: Invalid tracking ID - System shows error message<br>- 4b: No matching reports - System shows "not found" message |
| **Business Rules** | - Tracking ID format: TUPI-YYYYMMDD-XXXX<br>- Email must match registered email exactly |

### UC-03: Communication with Admin
| ID | UC-03: Send/Receive Messages |
|----|------------------------------|
| **Actor** | Citizen |
| **Description** | Exchange messages with administrators regarding reports |
| **Preconditions** | - Citizen has accessed their report details<br>- Report is not resolved |
| **Main Flow** | 1. Citizen views report details<br>2. Citizen types message in input field<br>3. Citizen clicks "Send" button<br>4. System saves message<br>5. System updates message list<br>6. (Optional) System sends notification to admin |
| **Postconditions** | - Message is saved in database<br>- Message is visible to both parties<br>- Communication thread is updated |
| **Alternative Flows** | - 3a: Empty message - System shows validation error<br>- 3b: Network error - System shows retry option |
| **Business Rules** | - Messages cannot be sent after resolution<br>- Message content is required<br>- Timestamp is automatically recorded |

### UC-04: Feedback Submission
| ID | UC-04: Submit Service Feedback |
|----|--------------------------------|
| **Actor** | Citizen |
| **Description** | Provide satisfaction rating and comments for resolved reports |
| **Preconditions** | - Report status is "Resolved"<br>- Feedback has not been previously submitted |
| **Main Flow** | 1. Citizen accesses resolved report<br>2. Citizen clicks "Feedback" tab<br>3. Citizen selects star rating (1-5)<br>4. Citizen enters optional comments<br>5. Citizen clicks "Submit Feedback"<br>6. System saves feedback<br>7. System displays thank you message |
| **Alternative Flows** | - 5a: No rating selected - System shows validation error<br>- 5b: Feedback already submitted - System shows message |
| **Business Rules** | - Only one feedback per report<br>- Rating scale: 1 (Very Dissatisfied) to 5 (Very Satisfied)<br>- Comments are optional |

---

## Analytics Module Use Cases

### UC-AN-01: View Analytics Dashboard
| ID | UC-AN-01: View Analytics Dashboard |
| **Preconditions** | - Administrator has valid credentials<br>- Administrator is logged in |
| **Main Flow** | 1. Administrator navigates to admin login<br>2. Administrator enters username and password<br>3. System validates credentials<br>4. System displays dashboard<br>5. Dashboard shows statistics, charts, and recent reports |
| **Postconditions** | - Administrator is authenticated<br>- Dashboard data is loaded<br>- Real-time updates are active |
| **Alternative Flows** | - 3a: Invalid credentials - System shows error message<br>- 3b: Account locked - System shows contact admin message |
| **Business Rules** | - Session timeout after 30 minutes<br>- Maximum 3 failed login attempts |

### UC-06: Report Management
| ID | UC-06: Manage Incident Reports |
|----|--------------------------------|
| **Actor** | Administrator |
| **Description** | View, filter, sort, and manage all incident reports |
| **Preconditions** | - Administrator is logged in<br>- Reports exist in system |
| **Main Flow** | 1. Administrator accesses "Reports" page<br>2. System displays list of all reports<br>3. Administrator applies filters (status, category, date, etc.)<br>4. Administrator sorts reports by various criteria<br>5. Administrator clicks on report to view details<br>6. Administrator can update status, assign, or resolve |
| **Postconditions** | - Report list is displayed<br>- Filters are applied<br>- Report details are accessible |
| **Alternative Flows** | - 2a: No reports found - System shows empty state<br>- 3a: Invalid filter criteria - System resets filters |
| **Business Rules** | - All reports are visible by default<br>- Pagination for large datasets<br>- Real-time updates for new reports |

### UC-07: Report Status Updates
| ID | UC-07: Update Report Status |
|----|-----------------------------|
| **Actor** | Administrator |
| **Description** | Change the status of incident reports |
| **Preconditions** | - Administrator is logged in<br>- Report exists and is accessible |
| **Main Flow** | 1. Administrator views report details<br>2. Administrator clicks status update button<br>3. System displays status options<br>4. Administrator selects new status<br>5. System confirms status change<br>6. System updates report<br>7. System logs the change<br>8. (Optional) System notifies citizen |
| **Postconditions** | - Report status is updated<br>- Change is logged in audit trail<br>- Notifications are sent if applicable |
| **Alternative Flows** | - 4a: Invalid status transition - System shows error<br>- 5a: Update fails - System shows retry option |
| **Business Rules** | - Status flow: Pending → In Progress → Resolved<br>- Escalated status is automatic<br>- Cannot change status of resolved reports |

### UC-08: Resolution Time Management
| ID | UC-08: Set Resolution Timeframes |
|----|-----------------------------------|
| **Actor** | Administrator |
| **Description** | Set expected resolution time for reports |
| **Preconditions** | - Administrator is logged in<br>- Report is in "Pending" or "In Progress" status |
| **Main Flow** | 1. Administrator views report details<br>2. Administrator clicks "Set Resolution Time"<br>3. System displays modal with time input<br>4. Administrator enters hours (1-168)<br>5. Administrator clicks "Save Time"<br>6. System calculates expected resolution date<br>7. System updates report<br>8. System shows success message |
| **Postconditions** | - Expected resolution time is set<br>- Calculation is based on current time<br>- Report is updated in database |
| **Alternative Flows** | - 4a: Invalid hours - System shows validation error<br>- 6a: Calculation fails - System uses default |
| **Business Rules** | - Minimum 1 hour, maximum 168 hours (7 days)<br>- Standard guidelines: Urgent (1-6hrs), High (6-12hrs), Medium (12-24hrs), Low (24-168hrs) |

### UC-09: Communication Management
| ID | UC-09: Manage Citizen Communication |
|----|--------------------------------------|
| **Actor** | Administrator |
| **Description** | Send messages to citizens and manage communication threads |
| **Preconditions** | - Administrator is logged in<br>- Report exists and is accessible |
| **Main Flow** | 1. Administrator views report details<br>2. Administrator navigates to communication section<br>3. Administrator types message<br>4. Administrator clicks "Send"<br>5. System saves message<br>6. System updates message list<br>7. (Optional) System sends email notification |
| **Postconditions** | - Message is saved<br>- Communication thread is updated<br>- Citizen can view message |
| **Alternative Flows** | - 4a: Empty message - System shows validation error<br>- 5a: Save fails - System shows error message |
| **Business Rules** | - Messages can be sent until resolution<br>- Message content is required<br>- All messages are logged |

### UC-10: Report Export
| ID | UC-10: Export Report Data |
|----|---------------------------|
| **Actor** | Administrator |
| **Description** | Export reports to Excel or PDF format |
| **Preconditions** | - Administrator is logged in<br>- Reports exist for export |
| **Main Flow** | 1. Administrator accesses reports page<br>2. Administrator applies desired filters<br>3. Administrator clicks "Export" button<br>4. System displays export options (Excel/PDF)<br>5. Administrator selects format<br>6. System generates export file<br>7. System downloads file to administrator |
| **Postconditions** | - Export file is generated<br>- File contains filtered reports<br>- File is downloaded successfully |
| **Alternative Flows** | - 6a: Generation fails - System shows error<br>- 6b: Large dataset - System shows processing message |
| **Business Rules** | - Export includes all report fields<br>- Format requirements: Excel (.xlsx), PDF (.pdf)<br>- Maximum 1000 reports per export |

### UC-11: Notification Management
| ID | UC-11: Manage System Notifications |
|----|-----------------------------------|
| **Actor** | Administrator |
| **Description** | View and manage system notifications |
| **Preconditions** | - Administrator is logged in<br>- Notifications exist in system |
| **Main Flow** | 1. Administrator views dashboard header<br>2. Administrator clicks notification bell<br>3. System displays notification dropdown<br>4. Administrator views notification list<br>5. Administrator clicks notification to view details<br>6. System navigates to relevant report<br>7. System marks notification as read |
| **Postconditions** | - Notifications are displayed<br>- Unread count is updated<br>- Navigation to report occurs |
| **Alternative Flows** | - 3a: No notifications - System shows "No new notifications"<br>- 5a: Notification already read - System still navigates |
| **Business Rules** | - Notifications are generated automatically<br>- Unread count displays in badge<br>- Notifications are marked read on click |

---

## 🤖 System Use Cases

### UC-12: AI-Powered Classification
| ID | UC-12: Automatic Incident Classification |
|----|-------------------------------------------|
| **Actor** | System |
| **Description** | Automatically classify incidents into categories and departments |
| **Preconditions** | - New report is submitted<br>- Report description is available |
| **Main Flow** | 1. System receives new report<br>2. System extracts keywords from description<br>3. System matches keywords to classification rules<br>4. System determines category (Flood, Accident, Fire, Medical, Crime, Other)<br>5. System assigns department (MDRRMO, PNP, BFP, Health Office, Engineering)<br>6. System calculates confidence score<br>7. System updates report with classification<br>8. System logs classification results |
| **Postconditions** | - Report is classified<br>- Department is assigned<br>- Confidence score is recorded |
| **Alternative Flows** | - 4a: No keywords matched - System uses "Other" category<br>- 5a: Low confidence - System flags for manual review |
| **Business Rules** | - Priority keywords determine urgency<br>- Confidence threshold: 70%<br>- Manual review for low confidence classifications |

### UC-13: Priority Assessment
| ID | UC-13: Automatic Priority Assignment |
|----|--------------------------------------|
| **Actor** | System |
| **Description** | Automatically assign priority levels based on content analysis |
| **Preconditions** | - Report description is available<br>- Classification is completed |
| **Main Flow** | 1. System analyzes report description<br>2. System checks for urgency keywords<br>3. System assigns priority level<br>4. System validates priority assignment<br>5. System updates report priority |
| **Postconditions** | - Priority is assigned<br>- Report is queued appropriately |
| **Alternative Flows** | - 2a: No urgency keywords - System assigns "Medium" priority<br>- 3a: Conflicting keywords - System uses highest priority |
| **Business Rules** | - Urgent: fire, explosion, evacuation, injury<br>- High: flood, accident, crime<br>- Medium: garbage, pothole, streetlight<br>- Low: general inquiries |

### UC-14: Automatic Escalation
| ID | UC-14: Automatic Report Escalation |
|----|--------------------------------------|
| **Actor** | System |
| **Description** | Automatically escalate overdue reports |
| **Preconditions** | - Report has expected resolution time<br>- Current time exceeds expected time<br>- Report is not resolved |
| **Main Flow** | 1. System monitors report deadlines<br>2. System identifies overdue reports<br>3. System changes status to "Escalated"<br>4. System generates escalation notification<br>5. System notifies senior administrators<br>6. System logs escalation action |
| **Postconditions** | - Report is escalated<br>- Notifications are sent<br>- Audit trail is updated |
| **Alternative Flows** | - 2a: System error - Escalation is retried<br>- 5a: Notification fails - System logs error |
| **Business Rules** | - Escalation occurs automatically<br>- All overdue reports are escalated<br>- Escalation cannot be undone manually |

### UC-15: Notification Generation
| ID | UC-15: Generate System Notifications |
|----|--------------------------------------|
| **Actor** | System |
| **Description** | Generate notifications for various system events |
| **Preconditions** | - System event occurs (new report, status change, escalation) |
| **Main Flow** | 1. System detects trigger event<br>2. System creates notification message<br>3. System determines notification recipients<br>4. System saves notification to database<br>5. System updates unread counts<br>6. (Optional) System sends email/push notifications |
| **Postconditions** | - Notification is created<br>- Recipients are notified<br>- Unread counts are updated |
| **Alternative Flows** | - 4a: Save fails - System retries<br>- 6a: Email fails - System logs error |
| **Business Rules** | - Notifications are generated for all status changes<br>- New reports notify relevant departments<br>- Escalations notify senior staff |

---

## 📊 Use Case Priority Matrix

| Priority | Use Cases | Description |
|----------|------------|-------------|
| **High** | UC-01, UC-02, UC-05, UC-06, UC-07 | Core functionality for basic system operation |
| **Medium** | UC-03, UC-04, UC-08, UC-09, UC-11, UC-12, UC-13 | Important features for enhanced user experience |
| **Low** | UC-10, UC-14, UC-15 | Advanced features for system optimization |

---

## 🔐 Security Requirements

| Use Case | Security Requirements |
|----------|---------------------|
| All Admin UCs | Authentication, Authorization, Session Management |
| UC-01, UC-03, UC-04 | Input Validation, Data Sanitization |
| UC-10 | Export Permissions, Data Protection |
| All System UCs | Error Handling, Audit Logging |

---

## 📈 Performance Requirements

| Use Case | Performance Criteria |
|----------|---------------------|
| UC-01 | Response time < 3 seconds |
| UC-06 | Load 1000+ reports < 2 seconds |
| UC-10 | Export generation < 30 seconds |
| UC-12, UC-13 | Classification < 1 second |

---

## 🔄 Integration Points

| Use Case | Integration Requirements |
|----------|------------------------|
| UC-12, UC-13 | AI/NLP Processing |
| UC-10 | Excel/PDF Generation Libraries |
| UC-15 | Email/Push Notification Services |
| UC-01 | Map Services (OpenStreetMap) |

---

## 📝 Notes

1. **Error Handling**: All use cases must include proper error handling and user feedback
2. **Audit Trail**: All administrative actions must be logged for audit purposes
3. **Mobile Support**: All citizen-facing use cases must be mobile-responsive
4. **Offline Capability**: Consider offline functionality for critical use cases
5. **Scalability**: System must handle 1000+ concurrent users
6. **Data Privacy**: All user data must be protected according to privacy laws
7. **Accessibility**: Interface must comply with accessibility standards

---

*This use case matrix serves as the foundation for system development, testing, and documentation. All features should be traceable to these use cases.*

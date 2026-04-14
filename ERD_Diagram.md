# TUPI LGU Incident Management System - ERD

## Entity Relationship Diagram

```mermaid
erDiagram
    USERS {
        int id PK
        string username UK
        string email UK
        string password_hash
        string role
        string full_name
        boolean is_active
        datetime created_at
        datetime updated_at
        datetime last_login
    }

    REPORTS {
        int id PK
        string tracking_id UK
        string citizen_name
        string citizen_email
        string citizen_phone
        string category
        string priority
        string status
        text description
        string image_path
        string barangay
        decimal latitude
        decimal longitude
        string address
        string department
        datetime expected_resolution_time
        datetime actual_resolution_time
        int satisfaction_rating
        text satisfaction_comment
        datetime feedback_submitted_at
        datetime created_at
        datetime updated_at
    }

    MESSAGES {
        int id PK
        int report_id FK
        int sender_user_id FK
        string sender_type
        string sender_name
        string sender_email
        text message
        datetime created_at
        boolean is_read
    }

    NOTIFICATIONS {
        int id PK
        string recipient_type
        int recipient_id
        string title
        text message
        string notification_type
        int report_id FK
        boolean is_read
        datetime created_at
    }

    ESCALATION_LOGS {
        int id PK
        int report_id FK
        string escalated_from
        string escalated_to
        text reason
        datetime escalated_at
    }

    %% Relationships
    USERS ||--o{ MESSAGES : "sends"
    REPORTS ||--o{ MESSAGES : "has"
    REPORTS ||--o{ NOTIFICATIONS : "triggers"
    REPORTS ||--o{ ESCALATION_LOGS : "escalates"
    
    %% User to Messages (One to Many)
    USERS {
        int id PK
    }
    MESSAGES {
        int sender_user_id FK
    }
    
    %% Report to Messages (One to Many)
    REPORTS {
        int id PK
    }
    MESSAGES {
        int report_id FK
    }
    
    %% Report to Notifications (One to Many)
    REPORTS {
        int id PK
    }
    NOTIFICATIONS {
        int report_id FK
    }
    
    %% Report to Escalation Logs (One to Many)
    REPORTS {
        int id PK
    }
    ESCALATION_LOGS {
        int report_id FK
    }
```

## Database Schema Details

### 1. USERS Table
**Purpose:** User authentication and authorization

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INT | PRIMARY KEY, AUTO_INCREMENT | User identifier |
| username | VARCHAR(80) | UNIQUE, NOT NULL, INDEX | Login username |
| email | VARCHAR(120) | UNIQUE, NOT NULL, INDEX | User email |
| password_hash | VARCHAR(255) | NOT NULL | Encrypted password |
| role | ENUM('admin','staff') | NOT NULL DEFAULT 'staff', INDEX | User role |
| full_name | VARCHAR(100) | | Display name |
| is_active | BOOLEAN | DEFAULT TRUE, INDEX | Account status |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Account creation |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP ON UPDATE | Last update |
| last_login | DATETIME | | Last login time |

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INT | PRIMARY KEY, AUTO_INCREMENT | Report identifier |
| tracking_id | VARCHAR(20) | UNIQUE, NOT NULL | Public tracking number |
| citizen_name | VARCHAR(100) | | Reporter name |
| citizen_email | VARCHAR(120) | NOT NULL | Reporter email |
| citizen_phone | VARCHAR(20) | | Reporter phone |
| category | VARCHAR(50) | NOT NULL | Incident type |
| priority | ENUM('Low','Medium','High','Urgent') | NOT NULL DEFAULT 'Medium' | Priority level |
| status | ENUM('Pending','In Progress','Resolved','Escalated') | NOT NULL DEFAULT 'Pending' | Current status |
| description | TEXT | NOT NULL | Incident description |
| image_path | VARCHAR(255) | | Attached image file |
| barangay | VARCHAR(50) | | Location barangay |
| latitude | DECIMAL(10,8) | | GPS coordinates |
| longitude | DECIMAL(11,8) | | GPS coordinates |
| address | TEXT | | Full address |
| department | VARCHAR(100) | | Assigned department |
| expected_resolution_time | DATETIME | | Expected completion |
| actual_resolution_time | DATETIME | | Actual completion |
| satisfaction_rating | INT | | 1-5 rating (feedback) |
| satisfaction_comment | TEXT | | Feedback comment |
| feedback_submitted_at | DATETIME | | Feedback timestamp |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Report creation |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP ON UPDATE | Last update |

### 2. MESSAGES Table
**Purpose:** Communication between citizens and admins

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INT | PRIMARY KEY, AUTO_INCREMENT | Message identifier |
| report_id | INT | FOREIGN KEY → REPORTS(id) | Related report |
| sender_type | ENUM('citizen','admin') | NOT NULL | Message sender |
| sender_name | VARCHAR(100) | NOT NULL | Sender name |
| sender_email | VARCHAR(120) | NOT NULL | Sender email |
| message | TEXT | NOT NULL | Message content |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Message time |
| is_read | BOOLEAN | DEFAULT FALSE | Read status |

### 3. NOTIFICATIONS Table
**Purpose:** System notifications

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INT | PRIMARY KEY, AUTO_INCREMENT | Notification ID |
| recipient_type | VARCHAR(20) | NOT NULL | Recipient type |
| recipient_id | INT | NOT NULL | Recipient ID |
| title | VARCHAR(200) | NOT NULL | Notification title |
| message | TEXT | NOT NULL | Notification message |
| notification_type | ENUM('report','system') | NOT NULL | Type of notification |
| report_id | INT | FOREIGN KEY → REPORTS(id) | Related report |
| is_read | BOOLEAN | DEFAULT FALSE | Read status |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Creation time |

### 4. ESCALATION_LOGS Table
**Purpose:** Track report escalations

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INT | PRIMARY KEY, AUTO_INCREMENT | Escalation ID |
| report_id | INT | FOREIGN KEY → REPORTS(id) | Related report |
| escalated_from | VARCHAR(100) | | Original department |
| escalated_to | VARCHAR(100) | | Target department |
| reason | TEXT | | Escalation reason |
| escalated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Escalation time |

## Relationships Summary

### Primary Relationships:
1. **USERS ↔ MESSAGES**: One user can send multiple messages
2. **REPORTS ↔ MESSAGES**: One report can have multiple messages
3. **REPORTS ↔ NOTIFICATIONS**: One report can trigger multiple notifications
4. **REPORTS ↔ ESCALATION_LOGS**: One report can have multiple escalation logs

### Foreign Key Constraints:
- `MESSAGES.sender_user_id` → `USERS.id` (CASCADE DELETE)
- `MESSAGES.report_id` → `REPORTS.id` (CASCADE DELETE)
- `NOTIFICATIONS.report_id` → `REPORTS.id` (CASCADE DELETE)
- `ESCALATION_LOGS.report_id` → `REPORTS.id` (CASCADE DELETE)

## Business Rules

1. **Report Lifecycle**: Pending → In Progress → Resolved/Escalated
2. **Priority Levels**: Low < Medium < High < Urgent
3. **Feedback System**: Only resolved reports can receive feedback
4. **Escalation**: Reports can be escalated between departments
5. **Communication**: Messages flow between citizens and admins
6. **Notifications**: System generates notifications for report events

## Data Flow

1. **Citizen submits report** → REPORTS table
2. **System generates tracking ID** and notification
3. **Admin receives notification** → can view/update report
4. **Messages exchanged** → MESSAGES table
5. **Status updates** → may trigger notifications
6. **If escalated** → ESCALATION_LOGS table
7. **When resolved** → citizen can submit feedback
8. **Feedback stored** → REPORTS table (satisfaction fields)

## Indexes for Performance

```sql
-- Primary indexes are automatic
CREATE INDEX idx_reports_status ON reports(status);
CREATE INDEX idx_reports_priority ON reports(priority);
CREATE INDEX idx_reports_category ON reports(category);
CREATE INDEX idx_reports_created_at ON reports(created_at);
CREATE INDEX idx_messages_report_id ON messages(report_id);
CREATE INDEX idx_notifications_recipient ON notifications(recipient_type, recipient_id);
CREATE INDEX idx_notifications_is_read ON notifications(is_read);
```

## ERD Visualization Notes

- **Central Entity**: REPORTS is the main entity connecting all others
- **Communication Flow**: MESSAGES enable citizen-admin communication
- **Alert System**: NOTIFICATIONS keep users informed
- **Audit Trail**: ESCALATION_LOGS track department transfers
- **Feedback Loop**: Satisfaction ratings stored in REPORTS itself

This ERD represents the actual database structure of the TUPI incident management system with communication, tracking, and feedback capabilities.

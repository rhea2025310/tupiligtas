-- Add feedback columns to reports table
ALTER TABLE reports 
ADD COLUMN satisfaction_rating INT NULL COMMENT 'Citizen satisfaction rating (1-5 stars)',
ADD COLUMN satisfaction_comment TEXT NULL COMMENT 'Citizen feedback comment',
ADD COLUMN feedback_submitted_at DATETIME NULL COMMENT 'When feedback was submitted';

-- Add index for feedback queries
ALTER TABLE reports 
ADD INDEX idx_satisfaction_rating (satisfaction_rating),
ADD INDEX idx_feedback_submitted_at (feedback_submitted_at);

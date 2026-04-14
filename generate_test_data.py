#!/usr/bin/env python3
"""
Test Data Generator for TUPI System
Generates 50+ diverse reports for testing purposes
"""

import sys
import os
import random
from datetime import datetime, timedelta
from datetime import date as dt_date

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models.report import Report, CATEGORIES, DEPARTMENTS, STATUSES, PRIORITIES

def generate_test_reports(num_reports=50):
    """Generate diverse test reports"""
    
    app = create_app()
    
    with app.app_context():
        print(f"Generating {num_reports} test reports...")
        
        # Sample data pools
        barangays = ["Acmonan", "Bagumbayan", "Bato", "Cabayao", "Calingcaguing", 
                    "Dolores", "Don Mariano Marcos", "Guinobatan", "Ilocos Sur", 
                    "Lamot", "Maasin", "Mabini", "Malabago", "Maliao", "Matalangbong",
                    "Nabonton", "Palapala", "Pandan", "Pitogo", "Poblacion", 
                    "San Antonio", "San Isidro", "San Jose", "San Juan", "San Roque",
                    "San Vicente", "Santa Cruz", "Santa Maria", "Santa Rita", "Santo Rosario"]
        
        streets = ["Main Street", "Rizal Avenue", "Quezon Highway", "Mabini Road", 
                  "Bonifacio Street", "Luna Avenue", "Aquino Road", "Gomez Street",
                  "Reyes Avenue", "Santos Road", "Cruz Street", "Morales Avenue",
                  "Garcia Road", "Flores Street", "Martinez Avenue", "Lopez Road"]
        
        # Tagalog and English descriptions for each category
        descriptions = {
            "Flood": [
                "Malakas na ulan at baha sa lugar na ito",
                "Nagbabaha ang kalsada dahil sa matinding bagyo",
                "Heavy flooding in the area due to continuous rain",
                "Street submerged in flood water",
                "Baha hanggang tuhod na hindi pa tumatila",
                "Flash flood warning sa barangay",
                "Nag-overflow ang ilog dahil sa pag-ulan"
            ],
            "Accident": [
                "May aksidente sa kalsada, involve ang 2 sasakyan",
                "Car collision sa intersection na ito",
                "Traffic accident na may mga nasaktan",
                "Vehicle crash sa highway",
                "Banggaan ng motorsiklo at kotse",
                "Hit and run incident sa lugar",
                "Road accident na kailangan ng rescue"
            ],
            "Fire": [
                "May sunog sa bahay na ito",
                "Burning building na kailangan ng tulong",
                "Fire incident sa commercial area",
                "Sunog sa store na katabi ng school",
                "House fire na kailangan ng fire department",
                "Apoy na kumakalat sa neighborhood",
                "Emergency fire situation sa lugar"
            ],
            "Medical": [
                "May taong nag-collapse sa sidewalk",
                "Medical emergency na kailangan ng ambulance",
                "Person injured sa accident na ito",
                "May nagkasakit na kailangan ng tulong medikal",
                "Emergency medical situation",
                "May biktima na nangangailangan ng first aid",
                "Medical assistance needed urgently"
            ],
            "Crime": [
                "May holdup incident sa lugar na ito",
                "Nakaw ang mga gamit sa bahay",
                "Robbery sa commercial establishment",
                "Snatching incident sa kalsada",
                "Burglary sa residential area",
                "Theft incident na kailangan ng pulis",
                "Crime scene na kailangan ng investigation"
            ],
            "Other": [
                "May problema sa kalsadang may butas",
                "Garbage collection issue sa barangay",
                "Noise complaint sa neighborhood",
                "Street light na sira",
                "Water pipe na may leak",
                "Road maintenance na kailangan",
                "Infrastructure problem sa lugar"
            ]
        }
        
        # Citizen names and emails
        citizen_names = ["Juan Santos", "Maria Reyes", "Jose Cruz", "Ana Garcia", 
                         "Pedro Martinez", "Rosa Lopez", "Carlos Rodriguez", "Elena Hernandez",
                         "Miguel Gonzalez", "Sofia Diaz", "Antonio Torres", "Isabella Flores",
                         "Francisco Ramos", "Carmen Castillo", "Luis Salazar", "Patricia Morales",
                         "Ricardo Ortiz", "Gabriela Vargas", "Alberto Silva", "Monica Fernandez"]
        
        generated_reports = []
        
        for i in range(num_reports):
            # Random selection
            category = random.choice(CATEGORIES)
            status = random.choice(STATUSES)
            priority = random.choice(PRIORITIES)
            barangay = random.choice(barangays)
            street = random.choice(streets) if random.random() > 0.3 else None
            citizen_name = random.choice(citizen_names)
            
            # Generate coordinates (roughly around Philippines)
            latitude = round(random.uniform(13.5, 14.0), 6)
            longitude = round(random.uniform(121.0, 122.0), 6)
            
            # Select description
            description = random.choice(descriptions[category])
            
            # Generate citizen email
            email_base = citizen_name.lower().replace(' ', '.').replace('.', '')
            citizen_email = f"{email_base}{random.randint(1, 99)}@gmail.com"
            
            # Random creation time (last 30 days)
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            created_at = datetime.now() - timedelta(days=days_ago, hours=hours_ago)
            
            # Set expected/actual resolution times based on status
            expected_resolution_time = None
            actual_resolution_time = None
            
            if status != "Pending":
                # Set expected resolution time (1-7 days after creation)
                expected_resolution_time = created_at + timedelta(days=random.randint(1, 7))
                
                if status == "Resolved":
                    # Set actual resolution time (0-3 days after expected)
                    resolution_delay = random.randint(0, 3)
                    actual_resolution_time = expected_resolution_time + timedelta(days=resolution_delay)
            
            # Create report
            report = Report(
                description=description,
                category=category,
                department=random.choice(DEPARTMENTS),
                ai_confidence=round(random.uniform(0.7, 0.95), 2),
                barangay=barangay,
                street=street,
                latitude=latitude,
                longitude=longitude,
                status=status,
                priority=priority,
                expected_resolution_time=expected_resolution_time,
                actual_resolution_time=actual_resolution_time,
                citizen_email=citizen_email,
                citizen_name=citizen_name,
                created_at=created_at,
                updated_at=created_at
            )
            
            # Add feedback for resolved reports (30% chance)
            if status == "Resolved" and random.random() > 0.7:
                rating = random.randint(1, 5)
                comments = [
                    "Mabuti ang paglilingkod ng department",
                    "Fast response, thank you!",
                    "Maayos ang paghandle ng problema",
                    "Satisfied with the service",
                    "Could be faster but okay",
                    "Poor service, very slow",
                    "Good job sa mga responders"
                ]
                
                feedback_comment = random.choice(comments) if random.random() > 0.5 else None
                feedback_submitted_at = actual_resolution_time + timedelta(hours=random.randint(1, 24))
                
                report.satisfaction_rating = rating
                report.satisfaction_comment = feedback_comment
                report.feedback_submitted_at = feedback_submitted_at
            
            generated_reports.append(report)
            db.session.add(report)
        
        # Commit to database
        try:
            db.session.commit()
            print(f"Successfully generated {num_reports} test reports!")
            
            # Print statistics
            print("\n=== Generated Report Statistics ===")
            print(f"Total Reports: {num_reports}")
            
            print("\n--- By Category ---")
            for cat in CATEGORIES:
                count = sum(1 for r in generated_reports if r.category == cat)
                print(f"{cat}: {count}")
            
            print("\n--- By Status ---")
            for stat in STATUSES:
                count = sum(1 for r in generated_reports if r.status == stat)
                print(f"{stat}: {count}")
            
            print("\n--- By Priority ---")
            for pri in PRIORITIES:
                count = sum(1 for r in generated_reports if r.priority == pri)
                print(f"{pri}: {count}")
            
            print("\n--- Feedback Statistics ---")
            resolved_with_feedback = sum(1 for r in generated_reports 
                                        if r.status == "Resolved" and r.satisfaction_rating)
            total_resolved = sum(1 for r in generated_reports if r.status == "Resolved")
            print(f"Resolved with Feedback: {resolved_with_feedback}/{total_resolved}")
            
            if resolved_with_feedback > 0:
                avg_rating = sum(r.satisfaction_rating for r in generated_reports 
                               if r.satisfaction_rating) / resolved_with_feedback
                print(f"Average Rating: {avg_rating:.2f}/5")
            
        except Exception as e:
            print(f"Error generating reports: {e}")
            db.session.rollback()

if __name__ == "__main__":
    # Generate 50+ reports (you can change this number)
    generate_test_reports(55)

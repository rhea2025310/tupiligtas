#!/usr/bin/env python3
"""
Comprehensive Test Data Generator for TUPI System
Generates 100+ reports spanning multiple months with realistic data distribution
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

def generate_comprehensive_reports(num_reports=120):
    """Generate 100+ comprehensive test reports spanning multiple months"""
    
    app = create_app()
    
    with app.app_context():
        print(f"Generating {num_reports} comprehensive test reports...")
        
        # Expanded data pools for more variety
        barangays = ["Acmonan", "Bagumbayan", "Bato", "Cabayao", "Calingcaguing", 
                    "Dolores", "Don Mariano Marcos", "Guinobatan", "Ilocos Sur", 
                    "Lamot", "Maasin", "Mabini", "Malabago", "Maliao", "Matalangbong",
                    "Nabonton", "Palapala", "Pandan", "Pitogo", "Poblacion", 
                    "San Antonio", "San Isidro", "San Jose", "San Juan", "San Roque",
                    "San Vicente", "Santa Cruz", "Santa Maria", "Santa Rita", "Santo Rosario",
                    "Buenavista", "Cebulan", "Datal Batu", "Datal Paglaum", "Datal Tampalon",
                    "Kablak", "Linan", "Lunen", "New Cuyapo", "Poblacion Poloyango"]
        
        streets = ["Main Street", "Rizal Avenue", "Quezon Highway", "Mabini Road", 
                  "Bonifacio Street", "Luna Avenue", "Aquino Road", "Gomez Street",
                  "Reyes Avenue", "Santos Road", "Cruz Street", "Morales Avenue",
                  "Garcia Road", "Flores Street", "Martinez Avenue", "Lopez Road",
                  "Hernandez Street", "Vargas Avenue", "Castillo Road", "Salazar Street",
                  "Ortiz Avenue", "Silva Road", "Fernandez Avenue", "Torres Street",
                  "Del Rosario Road", "Santos Avenue", "Pineda Street", "David Road"]
        
        # More diverse descriptions for each category
        descriptions = {
            "Flood": [
                "Malakas na ulan at baha sa lugar na ito",
                "Nagbabaha ang kalsada dahil sa matinding bagyo",
                "Heavy flooding in the area due to continuous rain",
                "Street submerged in flood water",
                "Baha hanggang tuhod na hindi pa tumatila",
                "Flash flood warning sa barangay",
                "Nag-overflow ang ilog dahil sa pag-ulan",
                "Low-lying areas affected by floodwaters",
                "Residential areas flooded after heavy rainfall",
                "Roads impassable due to rising flood waters",
                "Evacuation needed due to flood threat",
                "Agricultural lands damaged by flooding"
            ],
            "Accident": [
                "May aksidente sa kalsada, involve ang 2 sasakyan",
                "Car collision sa intersection na ito",
                "Traffic accident na may mga nasaktan",
                "Vehicle crash sa highway",
                "Banggaan ng motorsiklo at kotse",
                "Hit and run incident sa lugar",
                "Road accident na kailangan ng rescue",
                "Multi-vehicle pileup on highway",
                "Motorcycle accident with injuries",
                "Truck overturned blocking traffic",
                "Pedestrian hit by vehicle",
                "School bus involved in accident"
            ],
            "Fire": [
                "May sunog sa bahay na ito",
                "Burning building na kailangan ng tulong",
                "Fire incident sa commercial area",
                "Sunog sa store na katabi ng school",
                "House fire na kailangan ng fire department",
                "Apoy na kumakalat sa neighborhood",
                "Emergency fire situation sa lugar",
                "Electrical fire in commercial building",
                "Kitchen fire spreading to adjacent rooms",
                "Forest fire approaching residential area",
                "Factory fire with toxic smoke",
                "Vehicle fire on main road"
            ],
            "Medical": [
                "May taong nag-collapse sa sidewalk",
                "Medical emergency na kailangan ng ambulance",
                "Person injured sa accident na ito",
                "May nagkasakit na kailangan ng tulong medikal",
                "Emergency medical situation",
                "May biktima na nangangailangan ng first aid",
                "Medical assistance needed urgently",
                "Heart attack victim needs immediate help",
                "Pregnant woman in labor emergency",
                "Child with high fever needs medical attention",
                "Elderly person fell and injured hip",
                "Multiple injuries from accident scene"
            ],
            "Crime": [
                "May holdup incident sa lugar na ito",
                "Nakaw ang mga gamit sa bahay",
                "Robbery sa commercial establishment",
                "Snatching incident sa kalsada",
                "Burglary sa residential area",
                "Theft incident na kailangan ng pulis",
                "Crime scene na kailangan ng investigation",
                "Shooting incident reported in area",
                "Vandalism in public property",
                "Illegal gambling operation busted",
                "Drug-related activity reported",
                "Domestic violence incident requiring intervention"
            ],
            "Other": [
                "May problema sa kalsadang may butas",
                "Garbage collection issue sa barangay",
                "Noise complaint sa neighborhood",
                "Street light na sira",
                "Water pipe na may leak",
                "Road maintenance na kailangan",
                "Infrastructure problem sa lugar",
                "Fallen tree blocking road",
                "Power outage affecting neighborhood",
                "Stray animals causing disturbance",
                "Illegal dumping in public area",
                "Broken water main flooding street"
            ]
        }
        
        # Expanded citizen names and emails
        citizen_names = [
            "Juan Santos", "Maria Reyes", "Jose Cruz", "Ana Garcia", 
            "Pedro Martinez", "Rosa Lopez", "Carlos Rodriguez", "Elena Hernandez",
            "Miguel Gonzalez", "Sofia Diaz", "Antonio Torres", "Isabella Flores",
            "Francisco Ramos", "Carmen Castillo", "Luis Salazar", "Patricia Morales",
            "Ricardo Ortiz", "Gabriela Vargas", "Alberto Silva", "Monica Fernandez",
            "Roberto Pineda", "Leticia David", "Manuel Del Rosario", "Cecilia Santos",
            "Javier Reyes", "Teresa Garcia", "Daniel Lopez", "Beatriz Martinez",
            "Fernando Rodriguez", "Laura Hernandez", "Rafael Gonzalez", "Carmen Diaz"
        ]
        
        generated_reports = []
        
        # Generate reports spanning the last 6 months
        end_date = datetime.now()
        start_date = end_date - timedelta(days=180)  # 6 months ago
        
        for i in range(num_reports):
            # Random creation date within the last 6 months
            days_ago = random.randint(0, 180)
            hours_ago = random.randint(0, 23)
            minutes_ago = random.randint(0, 59)
            created_at = start_date + timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)
            
            # Random selection
            category = random.choice(CATEGORIES)
            
            # Weight status distribution (more pending/in-progress for recent reports)
            if days_ago < 30:  # Recent reports
                status_weights = {"Pending": 0.4, "In Progress": 0.4, "Resolved": 0.15, "Escalated": 0.05}
            elif days_ago < 90:  # Medium age reports
                status_weights = {"Pending": 0.2, "In Progress": 0.3, "Resolved": 0.4, "Escalated": 0.1}
            else:  # Old reports
                status_weights = {"Pending": 0.1, "In Progress": 0.2, "Resolved": 0.6, "Escalated": 0.1}
            
            status = random.choices(list(status_weights.keys()), weights=list(status_weights.values()))[0]
            priority = random.choice(PRIORITIES)
            barangay = random.choice(barangays)
            street = random.choice(streets) if random.random() > 0.2 else None
            citizen_name = random.choice(citizen_names)
            
            # Generate coordinates (concentrated around Tupi but with some spread)
            if random.random() > 0.7:  # 70% around Tupi area
                latitude = round(random.uniform(6.2, 6.5), 6)
                longitude = round(random.uniform(124.8, 125.2), 6)
            else:  # 30% in surrounding areas
                latitude = round(random.uniform(6.0, 7.0), 6)
                longitude = round(random.uniform(124.5, 125.5), 6)
            
            # Select description
            description = random.choice(descriptions[category])
            
            # Generate citizen email
            email_base = citizen_name.lower().replace(' ', '.').replace('.', '')
            citizen_email = f"{email_base}{random.randint(1, 999)}@gmail.com"
            
            # Set expected/actual resolution times based on status and age
            expected_resolution_time = None
            actual_resolution_time = None
            
            if status != "Pending":
                # Expected resolution time based on priority
                if priority == "Urgent":
                    expected_days = random.randint(1, 3)
                elif priority == "High":
                    expected_days = random.randint(2, 5)
                elif priority == "Medium":
                    expected_days = random.randint(3, 7)
                else:
                    expected_days = random.randint(5, 10)
                
                expected_resolution_time = created_at + timedelta(days=expected_days)
                
                if status == "Resolved":
                    # Actual resolution time (can be before or after expected)
                    resolution_delay = random.randint(-2, 5)  # Can be early or late
                    actual_resolution_time = expected_resolution_time + timedelta(days=resolution_delay)
                    
                    # Ensure actual resolution is after creation
                    if actual_resolution_time < created_at:
                        actual_resolution_time = created_at + timedelta(hours=random.randint(1, 24))
            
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
            
            # Add feedback for resolved reports (40% chance)
            if status == "Resolved" and random.random() > 0.6:
                rating = random.randint(1, 5)
                comments = [
                    "Mabuti ang paglilingkod ng department",
                    "Fast response, thank you!",
                    "Maayos ang paghandle ng problema",
                    "Satisfied with the service",
                    "Could be faster but okay",
                    "Poor service, very slow",
                    "Good job sa mga responders",
                    "Excellent work by the team",
                    "Needs improvement in response time",
                    "Very professional handling of the situation"
                ]
                
                feedback_comment = random.choice(comments) if random.random() > 0.3 else None
                feedback_submitted_at = actual_resolution_time + timedelta(hours=random.randint(1, 72))
                
                report.satisfaction_rating = rating
                report.satisfaction_comment = feedback_comment
                report.feedback_submitted_at = feedback_submitted_at
            
            generated_reports.append(report)
            db.session.add(report)
        
        # Commit to database
        try:
            db.session.commit()
            print(f"Successfully generated {num_reports} comprehensive test reports!")
            
            # Print detailed statistics
            print("\n=== Comprehensive Report Statistics ===")
            print(f"Total Reports: {num_reports}")
            
            # Category distribution
            print("\n--- By Category ---")
            for cat in CATEGORIES:
                count = sum(1 for r in generated_reports if r.category == cat)
                print(f"{cat}: {count} ({count/num_reports*100:.1f}%)")
            
            # Status distribution
            print("\n--- By Status ---")
            for stat in STATUSES:
                count = sum(1 for r in generated_reports if r.status == stat)
                print(f"{stat}: {count} ({count/num_reports*100:.1f}%)")
            
            # Priority distribution
            print("\n--- By Priority ---")
            for pri in PRIORITIES:
                count = sum(1 for r in generated_reports if r.priority == pri)
                print(f"{pri}: {count} ({count/num_reports*100:.1f}%)")
            
            # Date range
            earliest = min(r.created_at for r in generated_reports)
            latest = max(r.created_at for r in generated_reports)
            print(f"\n--- Date Range ---")
            print(f"From: {earliest.strftime('%Y-%m-%d %H:%M')}")
            print(f"To: {latest.strftime('%Y-%m-%d %H:%M')}")
            print(f"Span: {(latest - earliest).days} days")
            
            # Feedback statistics
            resolved_with_feedback = sum(1 for r in generated_reports 
                                        if r.status == "Resolved" and r.satisfaction_rating)
            total_resolved = sum(1 for r in generated_reports if r.status == "Resolved")
            print(f"\n--- Feedback Statistics ---")
            print(f"Resolved with Feedback: {resolved_with_feedback}/{total_resolved}")
            
            if resolved_with_feedback > 0:
                avg_rating = sum(r.satisfaction_rating for r in generated_reports 
                               if r.satisfaction_rating) / resolved_with_feedback
                print(f"Average Rating: {avg_rating:.2f}/5")
            
            # Geographic distribution
            print(f"\n--- Geographic Distribution ---")
            tupi_area = sum(1 for r in generated_reports 
                           if 6.2 <= float(r.latitude) <= 6.5 and 124.8 <= float(r.longitude) <= 125.2)
            surrounding_area = num_reports - tupi_area
            print(f"Tupi Area: {tupi_area} ({tupi_area/num_reports*100:.1f}%)")
            print(f"Surrounding Areas: {surrounding_area} ({surrounding_area/num_reports*100:.1f}%)")
            
        except Exception as e:
            print(f"Error generating reports: {e}")
            db.session.rollback()

if __name__ == "__main__":
    # Generate 120 comprehensive reports spanning 6 months
    generate_comprehensive_reports(120)

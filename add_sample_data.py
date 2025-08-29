#!/usr/bin/env python3
"""
Script to add sample data to the agency website database
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import uuid
from datetime import datetime, timezone

# Sample data
SAMPLE_PROJECTS = [
    {
        "id": str(uuid.uuid4()),
        "title": "E-Commerce Platform Redesign",
        "description": "Complete redesign of a luxury fashion e-commerce platform with focus on user experience, mobile optimization, and conversion rate optimization. Increased sales by 40% within 3 months.",
        "image_url": "https://images.unsplash.com/photo-1606857521015-7f9fcf423740?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1Nzl8MHwxfHNlYXJjaHwxfHxwcm9mZXNzaW9uYWwlMjBvZmZpY2V8ZW58MHx8fHwxNzU2NDc3MTA4fDA&ixlib=rb-4.1.0&q=85",
        "preview_url": "https://example-ecommerce.demo",
        "category": "E-Commerce",
        "technologies": ["React", "Node.js", "MongoDB", "Stripe", "AWS"],
        "featured": True,
        "created_at": datetime.now(timezone.utc).isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "title": "FinTech Mobile Application",
        "description": "Secure mobile banking application with biometric authentication, real-time transactions, and comprehensive financial analytics dashboard.",
        "image_url": "https://images.pexels.com/photos/7552372/pexels-photo-7552372.jpeg",
        "preview_url": "https://fintech-demo.app",
        "category": "Mobile App",
        "technologies": ["React Native", "Django", "PostgreSQL", "Docker"],
        "featured": True,
        "created_at": datetime.now(timezone.utc).isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "title": "Healthcare Management System",
        "description": "Comprehensive healthcare management platform connecting patients, doctors, and healthcare providers with advanced appointment scheduling and telemedicine capabilities.",
        "image_url": "https://images.unsplash.com/photo-1497366754035-f200968a6e72?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1Nzl8MHwxfHNlYXJjaHwyfHxwcm9mZXNzaW9uYWwlMjBvZmZpY2V8ZW58MHx8fHwxNzU2NDc3MTA4fDA&ixlib=rb-4.1.0&q=85",
        "preview_url": "https://healthcare-demo.com",
        "category": "Healthcare",
        "technologies": ["Vue.js", "Laravel", "MySQL", "Redis", "Socket.io"],
        "featured": True,
        "created_at": datetime.now(timezone.utc).isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "title": "Real Estate Platform",
        "description": "Modern real estate platform with virtual tours, AI-powered property recommendations, and integrated mortgage calculator.",
        "image_url": "https://images.pexels.com/photos/7129654/pexels-photo-7129654.jpeg",
        "preview_url": "https://realestate-demo.com",
        "category": "Real Estate",
        "technologies": ["Angular", "Express.js", "MongoDB", "MapBox", "WebRTC"],
        "featured": False,
        "created_at": datetime.now(timezone.utc).isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "title": "Education Learning Platform",
        "description": "Interactive online learning platform with video courses, progress tracking, and gamification elements for enhanced student engagement.",
        "image_url": "https://images.unsplash.com/photo-1718220216044-006f43e3a9b1?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1Nzl8MHwxfHNlYXJjaHwzfHxwcm9mZXNzaW9uYWwlMjBvZmZpY2V8ZW58MHx8fHwxNzU2NDc3MTA4fDA&ixlib=rb-4.1.0&q=85",
        "preview_url": "https://edu-platform-demo.com",
        "category": "Education",
        "technologies": ["React", "FastAPI", "PostgreSQL", "Redis", "FFmpeg"],
        "featured": False,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
]

SAMPLE_TESTIMONIALS = [
    {
        "id": str(uuid.uuid4()),
        "client_name": "Sarah Johnson",
        "client_photo": "https://images.pexels.com/photos/33657183/pexels-photo-33657183.jpeg",
        "company": "TechCorp Solutions",
        "text": "Elite Studio transformed our digital presence completely. The team's attention to detail and innovative approach resulted in a 250% increase in user engagement. Their professionalism and technical expertise are unmatched.",
        "rating": 5,
        "created_at": datetime.now(timezone.utc).isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "client_name": "Michael Chen",
        "client_photo": "https://images.pexels.com/photos/33646670/pexels-photo-33646670.jpeg",
        "company": "InnovateNow Inc",
        "text": "Working with Elite Studio was an exceptional experience. They delivered our project ahead of schedule and exceeded all expectations. The quality of work and ongoing support has been phenomenal.",
        "rating": 5,
        "created_at": datetime.now(timezone.utc).isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "client_name": "Emily Rodriguez",
        "client_photo": "https://images.unsplash.com/photo-1739298061757-7a3339cee982?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzV8MHwxfHNlYXJjaHwxfHxleGVjdXRpdmUlMjBoZWFkc2hvdHxlbnwwfHx8fDE3NTY0NzcxMTl8MA&ixlib=rb-4.1.0&q=85",
        "company": "Digital Dynamics",
        "text": "The team at Elite Studio brought our vision to life with remarkable precision. Their strategic approach and creative solutions helped us achieve a 300% ROI within the first quarter after launch.",
        "rating": 5,
        "created_at": datetime.now(timezone.utc).isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "client_name": "David Thompson", 
        "client_photo": "https://images.pexels.com/photos/33657183/pexels-photo-33657183.jpeg",
        "company": "GrowthTech Ventures",
        "text": "Elite Studio's expertise in both design and development is impressive. They created a seamless user experience that significantly improved our customer satisfaction scores.",
        "rating": 4,
        "created_at": datetime.now(timezone.utc).isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "client_name": "Lisa Wang",
        "client_photo": "https://images.pexels.com/photos/33646670/pexels-photo-33646670.jpeg",
        "company": "Future Systems Ltd",
        "text": "Outstanding work from start to finish. Elite Studio's team understood our complex requirements and delivered a solution that streamlined our entire workflow. Highly recommended!",
        "rating": 5,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
]

async def add_sample_data():
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["test_database"]
    
    try:
        # Clear existing data
        await db.projects.delete_many({})
        await db.testimonials.delete_many({})
        
        # Insert sample projects
        await db.projects.insert_many(SAMPLE_PROJECTS)
        print(f"✅ Added {len(SAMPLE_PROJECTS)} sample projects")
        
        # Insert sample testimonials
        await db.testimonials.insert_many(SAMPLE_TESTIMONIALS)
        print(f"✅ Added {len(SAMPLE_TESTIMONIALS)} sample testimonials")
        
        print("🎉 Sample data added successfully!")
        
    except Exception as e:
        print(f"❌ Error adding sample data: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(add_sample_data())
"""
Attendance Management Module
Handles punch-in/punch-out and attendance logging
"""

import json
import os
from datetime import datetime, timedelta
import pandas as pd


class AttendanceManager:
    def __init__(self, attendance_file='data/attendance.json'):
        self.attendance_file = attendance_file
        self.attendance_data = []
        self.load_attendance()
        
    def load_attendance(self):
        """Load attendance records from file"""
        if os.path.exists(self.attendance_file):
            try:
                with open(self.attendance_file, 'r') as f:
                    self.attendance_data = json.load(f)
                print(f"Loaded {len(self.attendance_data)} attendance records")
            except Exception as e:
                print(f"Error loading attendance: {e}")
                self.attendance_data = []
        else:
            print("No existing attendance records found")
            
    def save_attendance(self):
        """Save attendance records to file"""
        os.makedirs(os.path.dirname(self.attendance_file), exist_ok=True)
        with open(self.attendance_file, 'w') as f:
            json.dump(self.attendance_data, f, indent=2)
            
    def get_today_status(self, name):
        """
        Get today's attendance status for a user
        Returns: dict with punch_in, punch_out times or None
        """
        today = datetime.now().strftime('%Y-%m-%d')
        
        for record in reversed(self.attendance_data):
            if record['name'] == name and record['date'] == today:
                return record
        
        return None
    
    def can_punch_in(self, name):
        """Check if user can punch in"""
        status = self.get_today_status(name)
        
        # No record today, can punch in
        if status is None:
            return True, "Ready to punch in"
        
        # Already punched in but not out
        if status.get('punch_in') and not status.get('punch_out'):
            return False, "Already punched in. Please punch out first."
        
        # Already completed punch in/out today
        if status.get('punch_in') and status.get('punch_out'):
            return False, "Already completed attendance for today"
        
        return True, "Ready to punch in"
    
    def can_punch_out(self, name):
        """Check if user can punch out"""
        status = self.get_today_status(name)
        
        # No punch in today
        if status is None or not status.get('punch_in'):
            return False, "Please punch in first"
        
        # Already punched out
        if status.get('punch_out'):
            return False, "Already punched out for today"
        
        return True, "Ready to punch out"
    
    def punch_in(self, name):
        """
        Record punch-in time
        Returns: (success, message)
        """
        can_punch, message = self.can_punch_in(name)
        
        if not can_punch:
            return False, message
        
        now = datetime.now()
        
        record = {
            'name': name,
            'date': now.strftime('%Y-%m-%d'),
            'punch_in': now.strftime('%Y-%m-%d %H:%M:%S'),
            'punch_out': None,
            'duration': None
        }
        
        self.attendance_data.append(record)
        self.save_attendance()
        
        return True, f"Punch-in successful at {now.strftime('%H:%M:%S')}"
    
    def punch_out(self, name):
        """
        Record punch-out time
        Returns: (success, message)
        """
        can_punch, message = self.can_punch_out(name)
        
        if not can_punch:
            return False, message
        
        now = datetime.now()
        today = now.strftime('%Y-%m-%d')
        
        # Find today's record
        for record in reversed(self.attendance_data):
            if record['name'] == name and record['date'] == today:
                record['punch_out'] = now.strftime('%Y-%m-%d %H:%M:%S')
                
                # Calculate duration
                punch_in_time = datetime.strptime(record['punch_in'], '%Y-%m-%d %H:%M:%S')
                duration = now - punch_in_time
                hours = duration.total_seconds() / 3600
                record['duration'] = f"{hours:.2f} hours"
                
                self.save_attendance()
                return True, f"Punch-out successful at {now.strftime('%H:%M:%S')}. Duration: {record['duration']}"
        
        return False, "No punch-in record found"
    
    def get_user_attendance(self, name, days=7):
        """Get attendance records for a user for last N days"""
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        user_records = [
            record for record in self.attendance_data
            if record['name'] == name and record['date'] >= cutoff_date
        ]
        
        return sorted(user_records, key=lambda x: x['date'], reverse=True)
    
    def get_all_attendance(self, days=7):
        """Get all attendance records for last N days"""
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        records = [
            record for record in self.attendance_data
            if record['date'] >= cutoff_date
        ]
        
        return sorted(records, key=lambda x: x['date'], reverse=True)
    
    def get_attendance_dataframe(self, days=7):
        """Get attendance as pandas DataFrame"""
        records = self.get_all_attendance(days)
        
        if not records:
            return pd.DataFrame(columns=['Name', 'Date', 'Punch In', 'Punch Out', 'Duration'])
        
        df = pd.DataFrame(records)
        df = df.rename(columns={
            'name': 'Name',
            'date': 'Date',
            'punch_in': 'Punch In',
            'punch_out': 'Punch Out',
            'duration': 'Duration'
        })
        
        return df[['Name', 'Date', 'Punch In', 'Punch Out', 'Duration']]
    
    def get_statistics(self, name=None):
        """Get attendance statistics"""
        if name:
            records = [r for r in self.attendance_data if r['name'] == name]
        else:
            records = self.attendance_data
        
        total_days = len(set(r['date'] for r in records))
        completed_days = len([r for r in records if r.get('punch_out')])
        
        # Calculate average duration
        durations = []
        for record in records:
            if record.get('duration'):
                hours = float(record['duration'].split()[0])
                durations.append(hours)
        
        avg_duration = sum(durations) / len(durations) if durations else 0
        
        return {
            'total_days': total_days,
            'completed_days': completed_days,
            'incomplete_days': total_days - completed_days,
            'average_duration': f"{avg_duration:.2f} hours"
        }

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import sqlite3
import os
import base64
import datetime
import json
from PIL import Image
import io
import numpy as np

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

# Create necessary directories
os.makedirs('static/candidates', exist_ok=True)

# Configure upload settings
UPLOAD_FOLDER = 'static/candidates'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def init_db():
    """Initialize the database with tables and sample data"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            face_encoding BLOB,
            has_voted BOOLEAN DEFAULT FALSE
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            party TEXT,
            photo_path TEXT,
            description TEXT,
            symbol TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voter_id INTEGER,
            candidate_id INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (voter_id) REFERENCES users (id),
            FOREIGN KEY (candidate_id) REFERENCES candidates (id)
        )
    ''')
    
    # Insert default admin
    admin_password = generate_password_hash('admin123')
    cursor.execute('INSERT OR IGNORE INTO admins (username, password_hash) VALUES (?, ?)', 
                  ('admin', admin_password))
    
    # Insert sample candidates with better descriptions
    sample_candidates = [
        ('John Doe', 'Democratic Party', 'static/candidates/john_doe.jpg', 'Experienced leader with focus on education and healthcare', '📚'),
        ('Jane Smith', 'Republican Party', 'static/candidates/jane_smith.jpg', 'Business leader promoting economic growth and job creation', '💼'),
        ('Mike Johnson', 'Independent Party', 'static/candidates/mike_johnson.jpg', 'Environmental advocate working for sustainable development', '🌱'),
        ('Sarah Wilson', 'Progressive Party', 'static/candidates/sarah_wilson.jpg', 'Healthcare professional dedicated to improving public health', '🏥'),
        ('David Brown', 'Conservative Party', 'static/candidates/david_brown.jpg', 'Law enforcement officer focused on community safety', '🛡️')
    ]
    
    for name, party, photo_path, description, symbol in sample_candidates:
        cursor.execute('INSERT OR IGNORE INTO candidates (name, party, photo_path, description, symbol) VALUES (?, ?, ?, ?, ?)', 
                      (name, party, photo_path, description, symbol))
    
    conn.commit()
    conn.close()

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect('voting.db')
    conn.row_factory = sqlite3.Row
    return conn

def is_blurry(image_array):
    """Check if image is blurry using OpenCV"""
    try:
        import cv2
        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
        variance = cv2.Laplacian(gray, cv2.CV_64F).var()
        return variance < 100
    except:
        return False

def create_default_candidate_photos():
    """Create default placeholder photos for candidates"""
    default_photos = [
        ('john_doe.jpg', 'John Doe'),
        ('jane_smith.jpg', 'Jane Smith'),
        ('mike_johnson.jpg', 'Mike Johnson'),
        ('sarah_wilson.jpg', 'Sarah Wilson'),
        ('david_brown.jpg', 'David Brown')
    ]
    
    for filename, name in default_photos:
        photo_path = os.path.join('static/candidates', filename)
        if not os.path.exists(photo_path):
            # Create a simple placeholder image
            img = Image.new('RGB', (300, 400), color='#f0f0f0')
            try:
                from PIL import ImageDraw, ImageFont
                draw = ImageDraw.Draw(img)
                # Try to use a default font, fallback to basic if not available
                try:
                    font = ImageFont.truetype("arial.ttf", 24)
                except:
                    font = ImageFont.load_default()
                
                # Add text to the image
                text = f"{name}\n\nPhoto\nRequired"
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                x = (300 - text_width) // 2
                y = (400 - text_height) // 2
                
                draw.text((x, y), text, fill='#666666', font=font)
                img.save(photo_path)
                print(f"Created placeholder photo for {name}")
            except Exception as e:
                print(f"Could not create placeholder for {name}: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        username = request.form['username']
        password = request.form['password']
        face_image = request.form.get('face_image', '')
        
        if not all([name, username, password, face_image]):
            flash('All fields are required!', 'error')
            return render_template('register.html')
        
        # Decode base64 image
        try:
            image_data = base64.b64decode(face_image.split(',')[1])
            image = Image.open(io.BytesIO(image_data))
            image_array = np.array(image)
            
            # Check if image is blurry
            if is_blurry(image_array):
                flash('Image is too blurry. Please take a clearer photo.', 'error')
                return render_template('register.html')
            
            # For now, we'll store the image data as a simple encoding
            face_encoding = base64.b64encode(image_data)
            
        except Exception as e:
            flash('Error processing image. Please try again.', 'error')
            return render_template('register.html')
        
        # Hash password
        password_hash = generate_password_hash(password)
        
        # Save to database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (name, username, password_hash, face_encoding, has_voted)
                VALUES (?, ?, ?, ?, FALSE)
            ''', (name, username, password_hash, face_encoding))
            
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists!', 'error')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['name'] = user['name']
            return redirect(url_for('facial_verification'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('login.html')

@app.route('/facial-verification', methods=['GET', 'POST'])
def facial_verification():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        face_image = request.form.get('face_image', '')
        
        if not face_image:
            flash('Please capture your face image!', 'error')
            return render_template('facial_verification.html')
        
        # Get stored face encoding
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT face_encoding FROM users WHERE id = ?', (session['user_id'],))
        user = cursor.fetchone()
        conn.close()
        
        if not user or not user['face_encoding']:
            flash('No face data found. Please register again.', 'error')
            return redirect(url_for('register'))
        
        # For now, we'll do a simple comparison
        try:
            # Decode current image
            current_image_data = base64.b64decode(face_image.split(',')[1])
            current_image = Image.open(io.BytesIO(current_image_data))
            
            # Decode stored image
            stored_image_data = base64.b64decode(user['face_encoding'])
            stored_image = Image.open(io.BytesIO(stored_image_data))
            
            # Simple size comparison (this is not secure, just for demo)
            if current_image.size == stored_image.size:
                flash('Face verification successful!', 'success')
                return redirect(url_for('vote'))
            else:
                flash('Face verification failed. Please try again.', 'error')
                
        except Exception as e:
            flash('Error during face verification. Please try again.', 'error')
    
    return render_template('facial_verification.html')

@app.route('/vote')
def vote():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if user has already voted
    cursor.execute('SELECT has_voted FROM users WHERE id = ?', (session['user_id'],))
    user = cursor.fetchone()
    
    if user['has_voted']:
        flash('You have already voted!', 'error')
        return redirect(url_for('results'))
    
    # Get candidates with all details
    cursor.execute('SELECT * FROM candidates ORDER BY name')
    candidates = cursor.fetchall()
    conn.close()
    
    return render_template('vote.html', candidates=candidates)

@app.route('/submit-vote', methods=['POST'])
def submit_vote():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    candidate_id = request.form.get('candidate_id')
    
    if not candidate_id:
        return jsonify({'success': False, 'message': 'No candidate selected'})
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Check if user has already voted
        cursor.execute('SELECT has_voted FROM users WHERE id = ?', (session['user_id'],))
        user = cursor.fetchone()
        
        if user['has_voted']:
            return jsonify({'success': False, 'message': 'You have already voted!'})
        
        # Record vote
        cursor.execute('''
            INSERT INTO votes (voter_id, candidate_id)
            VALUES (?, ?)
        ''', (session['user_id'], candidate_id))
        
        # Mark user as voted
        cursor.execute('''
            UPDATE users SET has_voted = TRUE WHERE id = ?
        ''', (session['user_id'],))
        
        conn.commit()
        
        # Return success response for AJAX
        return jsonify({'success': True, 'message': 'Vote recorded successfully!'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': 'Error recording vote'})
    finally:
        conn.close()

@app.route('/clear-votes', methods=['POST'])
def clear_votes():
    if 'admin_id' not in session:
        return jsonify({'success': False, 'message': 'Admin access required'})
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Clear all votes
        cursor.execute('DELETE FROM votes')
        
        # Reset all users' has_voted status
        cursor.execute('UPDATE users SET has_voted = FALSE')
        
        conn.commit()
        
        return jsonify({'success': True, 'message': 'All votes have been cleared successfully!'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': 'Error clearing votes'})
    finally:
        conn.close()

@app.route('/vote-success')
def vote_success():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('vote_success.html')

@app.route('/results')
def results():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get total votes
    cursor.execute('SELECT COUNT(*) as total FROM votes')
    total_votes = cursor.fetchone()['total']
    
    # Get votes per candidate with all details
    cursor.execute('''
        SELECT c.id, c.name, c.party, c.photo_path, c.description, c.symbol, COUNT(v.id) as vote_count
        FROM candidates c
        LEFT JOIN votes v ON c.id = v.candidate_id
        GROUP BY c.id, c.name, c.party, c.photo_path, c.description, c.symbol
        ORDER BY vote_count DESC
    ''')
    candidates = cursor.fetchall()
    
    conn.close()
    
    return render_template('results.html', candidates=candidates, total_votes=total_votes)

@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM admins WHERE username = ?', (username,))
        admin = cursor.fetchone()
        conn.close()
        
        if admin and check_password_hash(admin['password_hash'], password):
            session['admin_id'] = admin['id']
            session['admin_username'] = admin['username']
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials!', 'error')
    
    return render_template('admin_login.html')

@app.route('/admin')
def admin_dashboard():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get statistics
    cursor.execute('SELECT COUNT(*) as count FROM users')
    total_users = cursor.fetchone()['count']
    
    cursor.execute('SELECT COUNT(*) as count FROM votes')
    total_votes = cursor.fetchone()['count']
    
    cursor.execute('SELECT COUNT(*) as count FROM candidates')
    total_candidates = cursor.fetchone()['count']
    
    # Calculate voter turnout percentage
    voter_turnout = round((total_votes / total_users * 100) if total_users > 0 else 0, 1)
    
    # Get candidates with vote counts
    cursor.execute('''
        SELECT c.*, COALESCE(vote_counts.vote_count, 0) as vote_count
        FROM candidates c
        LEFT JOIN (
            SELECT candidate_id, COUNT(*) as vote_count
            FROM votes
            GROUP BY candidate_id
        ) vote_counts ON c.id = vote_counts.candidate_id
        ORDER BY vote_count DESC
    ''')
    candidates = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin_dashboard.html', 
                         total_users=total_users,
                         total_votes=total_votes,
                         total_candidates=total_candidates,
                         voter_turnout=voter_turnout,
                         candidates=candidates)

@app.route('/add-candidate', methods=['POST'])
def add_candidate():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    
    name = request.form['name']
    party = request.form.get('party', 'Independent')
    description = request.form.get('description', '')
    symbol = request.form.get('symbol', '👤')
    photo = request.files.get('photo')
    
    if not name:
        flash('Name is required!', 'error')
        return redirect(url_for('admin_dashboard'))
    
    photo_path = None
    if photo and photo.filename and allowed_file(photo.filename):
        # Save photo with secure filename
        filename = secure_filename(photo.filename)
        # Add timestamp to avoid conflicts
        name_part = filename.rsplit('.', 1)[0]
        ext_part = filename.rsplit('.', 1)[1] if '.' in filename else 'jpg'
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{name_part}_{timestamp}.{ext_part}"
        
        photo_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        photo.save(photo_path)
        photo_path = f"static/candidates/{filename}"
    else:
        # Create a placeholder photo
        placeholder_filename = f"{name.lower().replace(' ', '_')}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        photo_path = f"static/candidates/{placeholder_filename}"
        
        # Create placeholder image
        img = Image.new('RGB', (300, 400), color='#f0f0f0')
        try:
            from PIL import ImageDraw, ImageFont
            draw = ImageDraw.Draw(img)
            try:
                font = ImageFont.truetype("arial.ttf", 20)
            except:
                font = ImageFont.load_default()
            
            text = f"{name}\n\nPhoto\nRequired"
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            x = (300 - text_width) // 2
            y = (400 - text_height) // 2
            
            draw.text((x, y), text, fill='#666666', font=font)
            img.save(photo_path)
        except Exception as e:
            print(f"Could not create placeholder: {e}")
    
    # Save to database
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO candidates (name, party, photo_path, description, symbol) 
        VALUES (?, ?, ?, ?, ?)
    ''', (name, party, photo_path, description, symbol))
    conn.commit()
    conn.close()
    
    flash('Candidate added successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/delete-candidate/<int:candidate_id>')
def delete_candidate(candidate_id):
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get photo path before deleting
    cursor.execute('SELECT photo_path FROM candidates WHERE id = ?', (candidate_id,))
    candidate = cursor.fetchone()
    
    if candidate and candidate['photo_path']:
        # Delete photo file
        try:
            if os.path.exists(candidate['photo_path']):
                os.remove(candidate['photo_path'])
        except:
            pass
    
    # Delete from database
    cursor.execute('DELETE FROM candidates WHERE id = ?', (candidate_id,))
    conn.commit()
    conn.close()
    
    flash('Candidate deleted successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    create_default_candidate_photos()
    app.run(debug=True, host='0.0.0.0', port=5000) 
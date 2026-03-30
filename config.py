class config:
    SQLALCHEMY_DATABASE_URI = 'postgresql://postgres:anuchinni329@localhost:5432/student_info_1'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # SECRET_KEY = "mysecret123"
    
    #photo code settings
    UPLOAD_FOLDER = 'static/uploads'
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
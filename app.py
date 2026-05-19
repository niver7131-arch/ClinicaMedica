from flask import Flask, render_template, request, redirect, url_for, flash, session
from functools import wraps
from models import db, Medico, Paciente, Consulta, Usuario
from controllers import (
    listar_medicos, registrar_medico, editar_medico, eliminar_medico,
    listar_pacientes, registrar_paciente, editar_paciente, eliminar_paciente,
    listar_consultas, registrar_consulta, editar_consulta, eliminar_consulta,
    historial_paciente, filtrar_por_fecha
)
import os

app = Flask(__name__)

# Configuración para producción en Render
app.secret_key = os.environ.get('SECRET_KEY', 'clave_secreta_12345')

# Usar base de datos en disco (Render no permite archivos locales persistentes)
# Para producción, usa PostgreSQL, pero para demo usamos SQLite
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "clinica.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# ==================== DECORADOR LOGIN ====================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('❌ Debes iniciar sesión primero', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== LOGIN ====================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        usuario = Usuario.query.filter_by(username=username).first()
        
        if usuario and usuario.check_password(password):
            session['user_id'] = usuario.id
            session['username'] = usuario.username
            flash('✅ Inicio de sesión exitoso', 'success')
            return redirect(url_for('index'))
        else:
            flash('❌ Usuario o contraseña incorrectos', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm = request.form['confirm_password']
        
        if not username or not password:
            flash('❌ Todos los campos son obligatorios', 'error')
            return redirect(url_for('register'))
        
        if password != confirm:
            flash('❌ Las contraseñas no coinciden', 'error')
            return redirect(url_for('register'))
        
        if Usuario.query.filter_by(username=username).first():
            flash('❌ El usuario ya existe', 'error')
            return redirect(url_for('register'))
        
        usuario = Usuario(username=username)
        usuario.set_password(password)
        db.session.add(usuario)
        db.session.commit()
        
        flash('✅ Usuario registrado exitosamente. Ahora inicia sesión', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('✅ Sesión cerrada', 'success')
    return redirect(url_for('login'))

# ==================== RUTAS PRINCIPALES ====================
@app.route('/')
@login_required
def index():
    total_medicos = Medico.query.count()
    total_pacientes = Paciente.query.count()
    total_consultas = Consulta.query.count()
    ultimas_consultas = Consulta.query.order_by(Consulta.fecha.desc()).limit(5).all()
    
    return render_template('index.html',
                         total_medicos=total_medicos,
                         total_pacientes=total_pacientes,
                         total_consultas=total_consultas,
                         ultimas_consultas=ultimas_consultas)

# ==================== MÉDICOS ====================
@app.route('/medicos')
@login_required
def medicos_listar():
    return listar_medicos()

@app.route('/medico/nuevo', methods=['GET', 'POST'])
@login_required
def medico_nuevo():
    return registrar_medico()

@app.route('/medico/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def medico_editar(id):
    return editar_medico(id)

@app.route('/medico/eliminar/<int:id>')
@login_required
def medico_eliminar(id):
    return eliminar_medico(id)

# ==================== PACIENTES ====================
@app.route('/pacientes')
@login_required
def pacientes_listar():
    return listar_pacientes()

@app.route('/paciente/nuevo', methods=['GET', 'POST'])
@login_required
def paciente_nuevo():
    return registrar_paciente()

@app.route('/paciente/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def paciente_editar(id):
    return editar_paciente(id)

@app.route('/paciente/eliminar/<int:id>')
@login_required
def paciente_eliminar(id):
    return eliminar_paciente(id)

# ==================== CONSULTAS ====================
@app.route('/consultas')
@login_required
def consultas_listar():
    return listar_consultas()

@app.route('/consulta/nuevo', methods=['GET', 'POST'])
@login_required
def consulta_nuevo():
    return registrar_consulta()

@app.route('/consulta/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def consulta_editar(id):
    return editar_consulta(id)

@app.route('/consulta/eliminar/<int:id>')
@login_required
def consulta_eliminar(id):
    return eliminar_consulta(id)

# ==================== EXTRAS ====================
@app.route('/historial/<int:id_paciente>')
@login_required
def historial_paciente_route(id_paciente):
    return historial_paciente(id_paciente)

@app.route('/filtrar_fecha', methods=['GET', 'POST'])
@login_required
def filtrar_fecha_route():
    return filtrar_por_fecha()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Crear usuario admin por defecto
        if not Usuario.query.filter_by(username='admin').first():
            admin = Usuario(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✅ Usuario admin creado: admin / admin123")
        print("✅ Base de datos creada exitosamente")
    app.run(debug=True, port=5000)

# Para Gunicorn (Render)
app = app
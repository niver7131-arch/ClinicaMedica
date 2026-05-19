from flask import render_template, request, redirect, url_for, flash
from models import db, Medico, Paciente, Consulta
from datetime import datetime, date

# ==================== MÉDICOS ====================
def listar_medicos():
    medicos = Medico.query.all()
    return render_template('medicos.html', datos=medicos)

def registrar_medico():
    if request.method == 'POST':
        nombre = request.form['nombre']
        especialidad = request.form['especialidad']
        telefono = request.form['telefono']
        correo = request.form['correo']
        
        if not nombre or not especialidad or not telefono or not correo:
            flash('❌ Todos los campos son obligatorios', 'error')
            return redirect(url_for('medico_nuevo'))
        
        if Medico.query.filter_by(correo=correo).first():
            flash('❌ El correo ya existe', 'error')
            return redirect(url_for('medico_nuevo'))
        
        medico = Medico(nombre=nombre, especialidad=especialidad, 
                       telefono=telefono, correo=correo)
        db.session.add(medico)
        db.session.commit()
        flash('✅ Médico registrado exitosamente', 'success')
        return redirect(url_for('medicos_listar'))
    
    return render_template('medico_form.html')

def editar_medico(id):
    medico = Medico.query.get_or_404(id)
    if request.method == 'POST':
        medico.nombre = request.form['nombre']
        medico.especialidad = request.form['especialidad']
        medico.telefono = request.form['telefono']
        medico.correo = request.form['correo']
        db.session.commit()
        flash('✅ Médico actualizado', 'success')
        return redirect(url_for('medicos_listar'))
    return render_template('medico_form.html', dato=medico)

def eliminar_medico(id):
    medico = Medico.query.get_or_404(id)
    if medico.consultas:
        flash(f'❌ No se puede eliminar al médico {medico.nombre} porque tiene consultas asociadas', 'error')
    else:
        db.session.delete(medico)
        db.session.commit()
        flash('✅ Médico eliminado', 'success')
    return redirect(url_for('medicos_listar'))

# ==================== PACIENTES ====================
def listar_pacientes():
    pacientes = Paciente.query.all()
    return render_template('pacientes.html', datos=pacientes)

def registrar_paciente():
    if request.method == 'POST':
        nombre = request.form['nombre']
        edad = request.form['edad']
        direccion = request.form['direccion']
        telefono = request.form['telefono']
        
        if not nombre or not edad or not direccion or not telefono:
            flash('❌ Todos los campos son obligatorios', 'error')
            return redirect(url_for('paciente_nuevo'))
        
        try:
            edad = int(edad)
        except ValueError:
            flash('❌ La edad debe ser un número válido', 'error')
            return redirect(url_for('paciente_nuevo'))
        
        paciente = Paciente(nombre=nombre, edad=edad, 
                           direccion=direccion, telefono=telefono)
        db.session.add(paciente)
        db.session.commit()
        flash('✅ Paciente registrado', 'success')
        return redirect(url_for('pacientes_listar'))
    
    return render_template('paciente_form.html')

def editar_paciente(id):
    paciente = Paciente.query.get_or_404(id)
    if request.method == 'POST':
        paciente.nombre = request.form['nombre']
        paciente.edad = request.form['edad']
        paciente.direccion = request.form['direccion']
        paciente.telefono = request.form['telefono']
        db.session.commit()
        flash('✅ Paciente actualizado', 'success')
        return redirect(url_for('pacientes_listar'))
    return render_template('paciente_form.html', dato=paciente)

def eliminar_paciente(id):
    paciente = Paciente.query.get_or_404(id)
    if paciente.consultas:
        flash(f'❌ No se puede eliminar al paciente {paciente.nombre} porque tiene consultas asociadas', 'error')
    else:
        db.session.delete(paciente)
        db.session.commit()
        flash('✅ Paciente eliminado', 'success')
    return redirect(url_for('pacientes_listar'))

# ==================== CONSULTAS ====================
def listar_consultas():
    consultas = Consulta.query.all()
    return render_template('consultas.html', datos=consultas)

def registrar_consulta():
    if request.method == 'POST':
        fecha_str = request.form['fecha']
        diagnostico = request.form['diagnostico']
        tratamiento = request.form['tratamiento']
        id_medico = request.form['id_medico']
        id_paciente = request.form['id_paciente']
        
        if not fecha_str or not diagnostico or not tratamiento:
            flash('❌ Todos los campos son obligatorios', 'error')
            return redirect(url_for('consulta_nuevo'))
        
        # ✅ CONVERTIR STRING A DATE
        fecha_date = datetime.strptime(fecha_str, '%Y-%m-%d').date()
        
        consulta = Consulta(
            fecha=fecha_date,
            diagnostico=diagnostico,
            tratamiento=tratamiento,
            id_medico=id_medico,
            id_paciente=id_paciente
        )
        db.session.add(consulta)
        db.session.commit()
        flash('✅ Consulta registrada', 'success')
        return redirect(url_for('consultas_listar'))
    
    medicos = Medico.query.all()
    pacientes = Paciente.query.all()
    return render_template('consulta_form.html', medicos=medicos, pacientes=pacientes)

def editar_consulta(id):
    consulta = Consulta.query.get_or_404(id)
    if request.method == 'POST':
        fecha_str = request.form['fecha']
        
        # ✅ CONVERTIR STRING A DATE
        consulta.fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
        consulta.diagnostico = request.form['diagnostico']
        consulta.tratamiento = request.form['tratamiento']
        consulta.id_medico = request.form['id_medico']
        consulta.id_paciente = request.form['id_paciente']
        
        db.session.commit()
        flash('✅ Consulta actualizada', 'success')
        return redirect(url_for('consultas_listar'))
    
    medicos = Medico.query.all()
    pacientes = Paciente.query.all()
    return render_template('consulta_form.html', dato=consulta, medicos=medicos, pacientes=pacientes)

def eliminar_consulta(id):
    consulta = Consulta.query.get_or_404(id)
    db.session.delete(consulta)
    db.session.commit()
    flash('✅ Consulta eliminada', 'success')
    return redirect(url_for('consultas_listar'))

# ==================== EXTRAS ====================
def historial_paciente(id_paciente):
    paciente = Paciente.query.get_or_404(id_paciente)
    consultas = Consulta.query.filter_by(id_paciente=id_paciente).order_by(Consulta.fecha.desc()).all()
    return render_template('historial.html', paciente=paciente, consultas=consultas)

def filtrar_por_fecha():
    consultas = []
    fecha = None
    if request.method == 'POST':
        fecha = request.form.get('fecha')
        if fecha:
            fecha_date = datetime.strptime(fecha, '%Y-%m-%d').date()
            consultas = Consulta.query.filter_by(fecha=fecha_date).all()
    return render_template('filtro_fecha.html', consultas=consultas, fecha=fecha)
def gerar_cronograma(materias, horas_por_dia):

    total_peso = 0

    for materia in materias:
        peso = materia.dificuldade + materia.prioridade
        total_peso += peso

    cronograma = []

    for materia in materias:

        peso = materia.dificuldade + materia.prioridade

        horas = (peso / total_peso) * horas_por_dia

        cronograma.append({
            "materia": materia.nome,
            "dificuldade": materia.dificuldade,
            "prioridade": materia.prioridade,
            "peso": peso,
            "horas": round(horas, 2)
        })

    return cronograma
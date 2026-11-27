import os

import psycopg2


alunos = []


def conectar_banco():
    database_url = os.getenv("DATABASE_URL")

    if database_url:
        return psycopg2.connect(database_url)

    return psycopg2.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=os.getenv("PGPORT", "5432"),
        dbname=os.getenv("PGDATABASE", "escola"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD", "root")
    )


def inicializar_banco():
    with conectar_banco() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS alunos (
                    matricula INTEGER PRIMARY KEY,
                    nome VARCHAR(150) NOT NULL,
                    idade INTEGER NOT NULL,
                    nota NUMERIC(4, 2) NOT NULL CHECK (nota >= 0 AND nota <= 10)
                )
            """)


def carregar_alunos():
    with conectar_banco() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("SELECT matricula, nome, idade, nota FROM alunos ORDER BY matricula")
            return [
                {"matricula": matricula, "nome": nome, "idade": idade, "nota": float(nota)}
                for matricula, nome, idade, nota in cursor.fetchall()
            ]


def adicionar_aluno():
    nome = input("Digite o nome do aluno: ")
    idade = int(input("Digite a idade do aluno: "))
    nota = float(input("Digite a nota do aluno: "))

    while nota < 0 or nota > 10:
        print("Nota inválida. Digite uma nota entre 0 e 10.")
        nota = float(input("Digite a nota do aluno: "))

    aluno = {
        "nome": nome,
        "idade": idade,
        "nota": nota
    }

    with conectar_banco() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("SELECT COALESCE(MAX(matricula), 0) + 1 FROM alunos")
            matricula = cursor.fetchone()[0]
            cursor.execute(
                "INSERT INTO alunos (matricula, nome, idade, nota) VALUES (%s, %s, %s, %s)",
                (matricula, aluno["nome"], aluno["idade"], aluno["nota"])
            )

    aluno["matricula"] = matricula
    alunos.append(aluno)
    print("Aluno cadastrado com sucesso.")


def listar_alunos():
    if len(alunos) == 0:
        print("Nenhum aluno cadastrado.")
    else:
        for aluno in alunos:
            print("Nome:", aluno["nome"])
            print("Idade:", aluno["idade"])
            print("Nota:", aluno["nota"])
            print()


def buscar_aluno():
    nome_busca = input("Digite o nome do aluno: ")
    encontrado = False

    for aluno in alunos:
        if aluno["nome"] == nome_busca:
            print("Nome:", aluno["nome"])
            print("Idade:", aluno["idade"])
            print("Nota:", aluno["nota"])
            encontrado = True

    if encontrado == False:
        print("Aluno não encontrado.")


def remover_aluno():
    nome_busca = input("Digite o nome do aluno: ")
    aluno_encontrado = next((aluno for aluno in alunos if aluno["nome"] == nome_busca), None)
    encontrado = aluno_encontrado is not None

    if encontrado:
        with conectar_banco() as conexao:
            with conexao.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM alunos WHERE matricula = %s",
                    (aluno_encontrado["matricula"],)
                )

        alunos.remove(aluno_encontrado)

    if encontrado == False:
        print("Aluno não encontrado.")
    else:
        print("Aluno removido com sucesso.")


def atualizar_aluno():
    matricula = int(input("Digite a matrícula do aluno: "))

    aluno_encontrado = next(
        (aluno for aluno in alunos if aluno["matricula"] == matricula), None
    )

    if aluno_encontrado is None:
        print("Aluno não encontrado.")
        return

    nome = input("Digite o novo nome do aluno: ")
    idade = int(input("Digite a nova idade do aluno: "))
    nota = float(input("Digite a nova nota do aluno: "))

    while nota < 0 or nota > 10:
        print("Nota inválida. Digite uma nota entre 0 e 10.")
        nota = float(input("Digite a nova nota do aluno: "))

    with conectar_banco() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(
                "UPDATE alunos SET nome = %s, idade = %s, nota = %s WHERE matricula = %s",
                (nome, idade, nota, matricula)
            )

    aluno_encontrado["nome"] = nome
    aluno_encontrado["idade"] = idade
    aluno_encontrado["nota"] = nota

    print("Aluno atualizado com sucesso.")


def mostrar_media():
    with conectar_banco() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("SELECT AVG(nota) FROM alunos")
            media = cursor.fetchone()[0]

    if media is None:
        print("Nenhum aluno cadastrado.")
    else:
        print("Média geral:", float(media))


try:
    inicializar_banco()
    alunos = carregar_alunos()
except psycopg2.Error as erro:
    print("Não foi possível conectar ao PostgreSQL.")
    print("Confira DATABASE_URL ou as variáveis PGHOST, PGPORT, PGDATABASE, PGUSER e PGPASSWORD.")
    print("Detalhes:", erro)
    raise SystemExit(1)


while True:
    print("1 - Adicionar aluno")
    print("2 - Listar todos os alunos")
    print("3 - Buscar aluno pelo nome")
    print("4 - Remover aluno")
    print("5 - Mostrar média geral das notas")
    print("6 - Atualizar dados do aluno")
    print("7 - Sair")

    opcao = input("Escolha uma opção: ")

    if opcao == "1":
        adicionar_aluno()

    elif opcao == "2":
        listar_alunos()

    elif opcao == "3":
        buscar_aluno()

    elif opcao == "4":
        remover_aluno()

    elif opcao == "5":
        mostrar_media()

    elif opcao == "6":
        atualizar_aluno()

    elif opcao == "7":
        print("Programa encerrado.")
        break

    else:
        print("Opção inválida.")

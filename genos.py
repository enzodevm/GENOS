import re

def validar_codigo_personalizado(codigo):
    """
    Verifica se o código personalizado usa APIs não suportadas no Cosmos.
    Retorna lista de avisos (strings) se algo suspeito for detectado.
    """
    avisos = []
    proibidos = [
        r'\bFile\b',
        r'\bDirectory\b',
        r'\bProcess\b',
        r'\bThread\b',
        r'\bTask\b',
        r'\bSocket\b',
        r'\bHttpClient\b',
        r'\bTimer\b',
        r'\bConsole.ReadKey\b',
        r'\bSystem\.IO\b',
        r'\bSystem\.Net\b',
        r'\bSystem\.Threading\b',
        r'\bSystem\.Diagnostics\b',
        # Adicione outros padrões conforme precisar
    ]
    for p in proibidos:
        if re.search(p, codigo):
            avisos.append(f"Aviso: uso de API possivelmente não suportada pelo Cosmos: {p}")
    return avisos

print("GERADOR DE KernelGenerated.cs para Cosmos\n")

nome_os = input("Nome do sistema operacional: ").strip()
descricao_os = input("Descrição do sistema operacional: ").strip()
prompt_terminal = input("Prompt do terminal (ex: >>> ): ").strip()

comandos_print = {}
comandos_personalizados = {}

print("\nAgora adicione comandos. Deixe o nome vazio para terminar.")
while True:
    cmd = input("Digite um comando (ou ENTER p/ terminar): ").strip()
    if not cmd:
        break

    tipo = input("Tipo de comando ('print' ou 'personalizado'): ").strip().lower()
    if tipo == "print":
        resposta = input(f"Resposta para '{cmd}': ")
        comandos_print[cmd] = resposta
    elif tipo == "personalizado":
        print("Digite o código C# para esse comando (digite 'FIM' numa linha para terminar):")
        codigo_linhas = []
        while True:
            linha = input()
            if linha.strip().upper() == "FIM":
                break
            codigo_linhas.append(linha)
        codigo_completo = "\n".join(codigo_linhas)

        # Validação de APIs
        avisos = validar_codigo_personalizado(codigo_completo)
        if avisos:
            print("\n".join(avisos))
            print("⚠️ Cuidado: seu código pode causar erro no Cosmos.\n")

        comandos_personalizados[cmd] = codigo_completo
    else:
        print("⚠ Tipo inválido. Use 'print' ou 'personalizado'.")

# Construção do trecho C# para comandos
comandos_checks = ""

for k, v in comandos_print.items():
    comandos_checks += f'            if (input == "{k}")\n'
    comandos_checks += f'            {{\n'
    comandos_checks += f'                Console.WriteLine("{v}");\n'
    comandos_checks += f'            }}\n'
    comandos_checks += f'            else '

for k, codigo in comandos_personalizados.items():
    comandos_checks += f'if (input == "{k}")\n'
    comandos_checks += "            {\n"
    for linha in codigo.split("\n"):
        comandos_checks += f"                {linha}\n"
    comandos_checks += "            }\n"
    comandos_checks += "            else "

if comandos_checks.endswith("else "):
    comandos_checks = comandos_checks[:-5]

CSharpTemplate = """using System;
using System.Collections.Generic;
using Sys = Cosmos.System;

namespace {os_name}
{{
    public class Kernel : Sys.Kernel
    {{
        protected override void BeforeRun()
        {{
            Console.Clear();
            Console.WriteLine("{os_desc}");
            Console.WriteLine("{os_name}");
        }}

        protected override void Run()
        {{
            Console.Write("{prompt}");
            var input = Console.ReadLine();

{comandos_checks}
            else
            {{
                Console.WriteLine("Comando nao reconhecido.");
            }}
        }}
    }}
}}
"""

cs_content = CSharpTemplate.format(
    os_name=nome_os,
    os_desc=descricao_os,
    prompt=prompt_terminal,
    comandos_checks=comandos_checks
)

with open(f"{os_name}.cs", "w", encoding="utf-8") as f:
    f.write(cs_content)

print(f"\n{os_name}.cs gerado com sucesso!")
print("⚠️ Verifique as mensagens de aviso sobre uso de APIs não suportadas antes de compilar.")

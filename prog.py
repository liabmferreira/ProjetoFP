# GRUPO: P14E

# Desenvolvam o trabalho neste ficheiro.
# Podem criar outros ficheiros e importá-los aqui.

import sys
import os
from datetime import datetime

#variaveis globais
limite_desconto= 5
taxa_desconto=0.10

def ler_produtos(nome_ficheiro):
    produtos={}
    try:
        f=open(nome_ficheiro,"r", encoding="utf-8")
        linhas=f.readlines()
        f.close()
    except OSError:
        print("Erro: não foi possível abrir o ficheiro", nome_ficheiro)
        return None
    except UnicodeDecodeError:
        print("Erro: o ficheiro", nome_ficheiro, "não está em UTF-8")
        return None

    for linha in linhas[1:]:
        linha=linha.rstrip("\n")
        if linha.strip() =="":
            continue
        partes=linha.split("\t")
        if len(partes) !=5:
            print("Linha ignorada (formato errado):", linha)
            continue
        try: 
            codigo=partes[0].strip()
            nome=partes[1].strip()
            categoria=partes[2].strip()
            preco=float(partes[3].replace(",","."))
            stock=int(partes[4])
        except ValueError:
            print("Linha ignorada por inválidos: ", linha)
            continue
        if codigo == "" or preco < 0 or stock < 0:
            print("Linha ignorada (código vazio ou valores negativos):", linha)
            continue
        if codigo in produtos:
            print("Linha ignorada (código repetido):", linha)
            continue
        produtos[codigo]={"nome": nome, "categoria": categoria, "preco":preco, "stock":stock}

    return produtos 

def guardar_produtos(nome_ficheiro, produtos):
    try:
        f=open(nome_ficheiro, "w", encoding="utf-8")
    except OSError:
        print("Erro: não foi possivel abrir ficheiro", nome_ficheiro)
        return False
    f.write("codigo\tnome\tcategoria\tpreco\tstock\n")
    for codigo in produtos:
        p=produtos[codigo]
        f.write(codigo + "\t"+ p["nome"]+ "\t" + p["categoria"]+ "\t" + format(p["preco"], ".2f") + "\t" + str(p["stock"]) + "\n")
    
    f.close()
    return True 

def consultar_produto(produtos, codigo):
    if codigo == "" or codigo is None:
        print("Código inválido.")
        input("Pressione Enter para continuar...")
        return
    if codigo in produtos:
        p=produtos[codigo]
        print("Código:", codigo)
        print("Nome:", p["nome"])
        print("Categoria:", p["categoria"])
        print("Preço:", format(p["preco"], ".2f"))

        print("Stock:", p["stock"])
        input("Pressione Enter para continuar...")
    else:
        print("Produto não encontrado.")
        input("Pressione Enter para continuar...")

def adicionar_produto_carrinho(carrinho, produtos, codigo, quantidade):
    if codigo == "" or codigo is None:
        print("Código inválido.")
        return False
    if codigo not in produtos:
        print("Produto não encontrado.")
        return False
    p=produtos[codigo]
    quantidade_no_carrinho = carrinho.get(codigo, 0)
    if quantidade > p["stock"] - quantidade_no_carrinho:
        print("Quantidade solicitada excede o stock disponível.")
        return False
    if quantidade <= 0:
        print("Quantidade inválida.")
        return False
    if p["stock"] <= quantidade_no_carrinho:
        print("Produto fora de stock.")
        return False
    if codigo in carrinho:
        carrinho[codigo] += quantidade
    else:
        carrinho[codigo] = quantidade
    print(f"{quantidade} unidade(s) do produto {p['nome']} adicionada(s) ao carrinho.")
    return True

def consultar_carrinho(carrinho, produtos):
    if not carrinho:
        print("O carrinho está vazio.")
        input("Pressione Enter para continuar...")
        return 0.0
    total=0.0
    total_unidades=0
    print("Carrinho de Compras:")
    for codigo, quantidade in carrinho.items():
        p=produtos[codigo]
        preco_bruto= p["preco"] * quantidade
        desconto, final=calcular_desconto(preco_bruto, quantidade)
        total += final
        total_unidades += quantidade
        print(f"Código: {codigo}, Nome: {p['nome']}, Quantidade: {quantidade}, Preço Unitário: {format(p['preco'], '.2f')}, Desconto: {format(desconto, '.2f')}, Preço Final: {format(final, '.2f')}")
    print(f"Total de {total_unidades} unidades - Total a pagar: {format(total, '.2f')}")
    input("Pressione Enter para continuar...")
    return total

def pagar_carrinho(carrinho, produtos):
    if not carrinho:
        print("O carrinho está vazio. Não há nada a pagar.")
        input("Pressione Enter para continuar...")
        return

    categorias=[]
    for codigo in carrinho:
        if produtos[codigo]["categoria"] not in categorias:

            categorias.append(produtos[codigo]["categoria"])
    categorias.sort()

    print("Fatura -", datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
    print(f"{'Código':<10} {'Produto':<35} {'Qtd':>5} {'Preço':>9} {'Subtot.':>9} {'Desc.':>9} {'Total':>9}")

    total_bruto=0.0
    total_desc=0.0
    for cat in categorias:
        print()
        print("[" +cat +"]")
        for codigo in carrinho:

            p=produtos[codigo]
            if p["categoria"] != cat:
                continue
            quantidade=carrinho[codigo]
            subtotal=p["preco"]*quantidade

            desc, _ = calcular_desconto(subtotal, quantidade)
            total_bruto+=subtotal
            total_desc+=desc
            print(f"{codigo:<10} {p['nome'][:35]:<35} {quantidade:>5} {p['preco']:>9.2f} {subtotal:>9.2f} {desc:>9.2f} {subtotal - desc:>9.2f}")

    print("-" * 92)
    print(f"{'Subtotal:':<82}{total_bruto:>10.2f}")
    print(f"{'Descontos:':<82}{-total_desc:>10.2f}")
    print(f"{'TOTAL A PAGAR:':<82}{total_bruto - total_desc:>10.2f}")
   
    for codigo in carrinho:
        produtos[codigo]["stock"]-=carrinho[codigo]
    carrinho.clear()
    print("Pagamento concluído.")
    input("Pressione Enter para continuar...")


def esvaziar_carrinho(carrinho):
    if not carrinho:
        print("O carrinho já está vazio.")
        input("Pressione Enter para continuar...")
        return
    resp=input("Esvaziar carrinho? (s/n): ").strip().lower()
    if resp in ['s', 'sim']:
        carrinho.clear()
        print("Carrinho esvaziado.")
    else:
        print("Operação cancelada.")
    input("Pressione Enter para continuar...")


def remover_do_carrinho(carrinho, produtos):
    if not carrinho:
        print("O carrinho está vazio.")
        input("Pressione Enter para continuar...")
        return

    print("Produtos no carrinho:")
    total_unidades=0
    for codigo, quantidade in carrinho.items():
        p=produtos[codigo]
        total_unidades += quantidade
        print(f"{codigo} - {p['nome']}: {quantidade} unidades")
    print(f"Total: {total_unidades} unidades")

    codigo=input("\nCódigo do produto a remover: ").strip()
    if codigo == "":
        print("Código não pode estar vazio.")
        input("Pressione Enter para continuar...")
        return
    if codigo not in carrinho:
        print("Produto não está no carrinho.")
        input("Pressione Enter para continuar...")
        return
    if codigo not in produtos:
        print("Produto não encontrado.")
        input("Pressione Enter para continuar...")
        return

    quantidade_atual = carrinho[codigo]
    resp=input(f"Remover quantas unidades? (1-{quantidade_atual}, Enter=todo): ").strip()

    if resp == "":
        del carrinho[codigo]
        print(f"{produtos[codigo]['nome']} removido do carrinho.")
    else:
        try:
            q=int(resp)
            if q < 1 or q > quantidade_atual:
                print(f"Quantidade inválida. Deve ser entre 1 e {quantidade_atual}.")
                input("Pressione Enter para continuar...")
                return
            if q == quantidade_atual:
                del carrinho[codigo]
                print(f"{produtos[codigo]['nome']} removido do carrinho.")
            else:
                carrinho[codigo] -= q
                print(f"{q} unidade(s) de {produtos[codigo]['nome']} removidas.")
        except ValueError:
            print("Quantidade inválida.")
            input("Pressione Enter para continuar...")
            return

    input("Pressione Enter para continuar...")


def calcular_desconto(total, quantidade):
    if quantidade >= limite_desconto:
        desconto = total * taxa_desconto
        return desconto, total - desconto
    return 0.0, total

def listar_produtos(produtos):
    print("=== CONSULTAR PRODUTOS ===")
    print("1 - Ver Todos" )
    print("2 - Filtrar por categoria")
    print("3 - Procurar por nome ")
    print("4 - Por preço máximo")
    print("5 - Ver um produto pelo código")
    op=input("Opção: ").strip()

    lista=[]
    if op=="1":
        for codigo in produtos:
            lista.append(codigo)
    elif op=="2":
        categorias=[]
        for codigo in produtos:
            if produtos[codigo]["categoria"] not in categorias:
                categorias.append(produtos[codigo]["categoria"])
        print("Categorias: ", ", ".join(categorias))


        cat=input("Categoria: ").strip().lower()
        for codigo in produtos:
            if produtos[codigo]["categoria"].lower()==cat:
                lista.append(codigo)
    elif op=="3":
        texto=input("Texto a procurar: ").strip().lower()
        for codigo in produtos:
            if texto in produtos[codigo]["nome"].lower():
                lista.append(codigo)
    elif op=="4":
        try:


            maximo=float(input("Preço máximo: ").replace(",","."))
        except ValueError:
            print("Preço inválido.")
            input("Pressione Enter para continuar...")
            return 
        for codigo in produtos:


            if produtos[codigo]["preco"] <=maximo:
                lista.append(codigo)
    elif op=="5":
        codigo=input("Código: ").strip()
        if codigo == "":
            print("Código não pode estar vazio.")
            input("Pressione Enter para continuar...")
            return
        if codigo not in produtos:
            print("Produto não encontrado.")
            input("Pressione Enter para continuar...")
            return
        consultar_produto(produtos, codigo)
        return 
    else:
        print("Opção inválida")
        input("Pressione Enter para continuar...")
        return
    if len(lista) == 0:
        print("Nenhum produto encontrado.")
        input("Pressione Enter para continuar...")
        return

    mostrar_lista(lista,produtos)

def mostrar_lista(lista, produtos):
    if len(lista)==0:
        print("Nenhum produto encontrado")
        input("Pressione Enter para continuar...")
        return
    print(f"{'Código':<10} {'Nome':<35} {'Categoria':<20} {'Preço':>8} {'Stock':>6}")


    for codigo in lista:
        p=produtos[codigo]
        print(f"{codigo:<10} {p['nome']:<35} {p['categoria']:<20} {p['preco']:>8.2f} {p['stock']:>6}")
    input("Pressione Enter para continuar...")


def main():
    if len(sys.argv)>1:
        ficheiro=sys.argv[1]
    else:
        ficheiro="produtos.txt"

    produtos=ler_produtos(ficheiro)
    if produtos is None:
        return 

    carrinho={}

    while True:
        os.system('clear' if os.name != 'nt' else 'cls')
        print("===Supermercado===")
        print("1 - Consultar Produtos")
        print("2 - Adicionar Produtos ao carrinho")
        print("3 - Consultar Carrinho")
        print("4 - Pagar e emitir Fatura")
        print("5 - Esvaziar carrinho")
        print("6 - Remover produto do carrinho")
        print("0 - Terminar e guardar stock")
        op=input("Opção: ").strip()


        print()

        if op=="1":
            listar_produtos(produtos)
        elif op=="2":
            codigo=input("Código do produto: ").strip()
            if codigo == "":
                print("Código não pode estar vazio.")
                input("Pressione Enter para continuar...")
                continue
            if codigo not in produtos:
                print("Produto não encontrado.")
                input("Pressione Enter para continuar...")
                continue
            try:
                quantidade=int(input("Quantidade: ").strip())
            except ValueError:
                print("Quantidade inválida.")
                input("Pressione Enter para continuar...")
                continue
            adicionar_produto_carrinho(carrinho, produtos, codigo, quantidade)
            input("Pressione Enter para continuar...")
        elif op=="3":
            consultar_carrinho(carrinho,produtos)
        elif op=="4":
            pagar_carrinho(carrinho,produtos)
        elif op=="5":
            esvaziar_carrinho(carrinho)
        elif op=="6":
            remover_do_carrinho(carrinho, produtos)
        elif op=="0":
            resp=input("Guardar stock? (s/n): ").strip().lower()
            if resp in ['s', 'sim']:
                nome=input("Ficheiro onde guardar (Enter = " + ficheiro + "): ").strip()
                if nome=="":
                    nome=ficheiro
                # Garantir que termina com .txt
                if not nome.endswith('.txt'):
                    nome += '.txt'
                if guardar_produtos(nome,produtos):
                    print("Stock guardado em", nome)
                    break
                input("Pressione Enter para continuar...")
            else:
                print("Stock não foi guardado.")
                break
        else:
            print("Opção inválida")
            input("Pressione Enter para continuar...")

if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nPrograma interrompido. O stock não foi guardado.")

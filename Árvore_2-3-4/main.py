class BTreeNode:
    def __init__(self, t=2, leaf=False):
        self.t = t         
        self.keys = []      
        self.children = []  
        self.leaf = leaf

    def __repr__(self):
        return f"BTreeNode(keys={self.keys}, leaf={self.leaf})"


class BTree234:
    def __init__(self, t=2, debug=False):
        self.t = t
        self.root = BTreeNode(t, leaf=True)
        self.debug = debug   

   
    def _log(self, msg: str):
        if self.debug:
            print(msg)

    
    def search(self, k, node=None):
        if node is None:
            node = self.root
        i = 0
        while i < len(node.keys) and k > node.keys[i]:
            i += 1
        if i < len(node.keys) and k == node.keys[i]:
            return (node, i)
        if node.leaf:
            return None
        return self.search(k, node.children[i])

    
    def _split_child(self, x, i):
        t = self.t
        y = x.children[i]
        self._log(f"[SPLIT] Dividindo filho {i} do nó {x.keys}, filho cheio = {y.keys}")

        z = BTreeNode(t, leaf=y.leaf)

        
        z.keys = y.keys[t:]         
        mid_key = y.keys[t-1]          
        y.keys = y.keys[:t-1]          

        if not y.leaf:
            z.children = y.children[t:]
            y.children = y.children[:t]

        x.children.insert(i+1, z)
        x.keys.insert(i, mid_key)

        self._log(f"[SPLIT] Subiu {mid_key}. "
                  f"Filho esquerdo={y.keys}, filho direito={z.keys}, pai agora={x.keys}")

    # ----------- Inserção -----------
    def insert(self, k):
        r = self.root
        if len(r.keys) == 2 * self.t - 1:   
            self._log(f"[INSERT] Raiz cheia {r.keys}, criando nova raiz e fazendo split.")
            s = BTreeNode(self.t, leaf=False)
            self.root = s
            s.children.insert(0, r)
            self._split_child(s, 0)
            self._insert_non_full(s, k)
        else:
            self._insert_non_full(r, k)

    def _insert_non_full(self, x, k):
        i = len(x.keys) - 1
        if x.leaf:
          
            self._log(f"[INSERT] Inserindo {k} em folha {x.keys}")
            x.keys.append(None)
            while i >= 0 and k < x.keys[i]:
                x.keys[i+1] = x.keys[i]
                i -= 1
            x.keys[i+1] = k
            self._log(f"[INSERT] Folha após inserção: {x.keys}")
        else:
           
            while i >= 0 and k < x.keys[i]:
                i -= 1
            i += 1
            self._log(f"[INSERT] Descendo com {k} para filho {i} do nó {x.keys} "
                      f"(filho tem {x.children[i].keys})")

           
            if len(x.children[i].keys) == 2 * self.t - 1:
                self._log(f"[INSERT] Filho {i} está cheio ({x.children[i].keys}), "
                          "fazendo split antes de descer.")
                self._split_child(x, i)
                if k > x.keys[i]:
                    i += 1
                    self._log(f"[INSERT] Após split, {k} vai para filho {i}.")
            self._insert_non_full(x.children[i], k)

  
    def _get_pred(self, node, idx):
        cur = node.children[idx]
        while not cur.leaf:
            cur = cur.children[-1]
        return cur.keys[-1]

    def _get_succ(self, node, idx):
        cur = node.children[idx+1]
        while not cur.leaf:
            cur = cur.children[0]
        return cur.keys[0]

    def _merge(self, node, idx):
        child = node.children[idx]
        sibling = node.children[idx+1]
        self._log(f"[MERGE] Mesclando filhos {idx} e {idx+1} no pai {node.keys}. "
                  f"Esq={child.keys}, Dir={sibling.keys}")

        child.keys.append(node.keys[idx])
        child.keys.extend(sibling.keys)
        if not child.leaf:
            child.children.extend(sibling.children)

        node.keys.pop(idx)
        node.children.pop(idx+1)

        self._log(f"[MERGE] Resultado do merge: nó filho={child.keys}, pai agora={node.keys}")
        return child

    def _borrow_from_prev(self, node, idx):
        child = node.children[idx]
        sibling = node.children[idx-1]
        self._log(f"[BORROW-PREV] Emprestando do irmão esquerdo. "
                  f"Pai={node.keys}, irmão esq={sibling.keys}, filho={child.keys}")

        child.keys.insert(0, node.keys[idx-1])
        if not child.leaf:
            child.children.insert(0, sibling.children.pop())
        node.keys[idx-1] = sibling.keys.pop()

        self._log(f"[BORROW-PREV] Após empréstimo: "
                  f"pai={node.keys}, irmão esq={sibling.keys}, filho={child.keys}")

    def _borrow_from_next(self, node, idx):
        child = node.children[idx]
        sibling = node.children[idx+1]
        self._log(f"[BORROW-NEXT] Emprestando do irmão direito. "
                  f"Pai={node.keys}, irmão dir={sibling.keys}, filho={child.keys}")

        child.keys.append(node.keys[idx])
        if not child.leaf:
            child.children.append(sibling.children.pop(0))
        node.keys[idx] = sibling.keys.pop(0)

        self._log(f"[BORROW-NEXT] Após empréstimo: "
                  f"pai={node.keys}, irmão dir={sibling.keys}, filho={child.keys}")

    def delete(self, k):
        self._log(f"\n[DELETE] Removendo {k} da árvore.")
        self._delete_internal(self.root, k)
        if len(self.root.keys) == 0 and not self.root.leaf:
            self._log("[DELETE] Raiz ficou vazia; descendo um nível.")
            self.root = self.root.children[0]

    def _delete_internal(self, node, k):
        t = self.t
        idx = 0
        while idx < len(node.keys) and k > node.keys[idx]:
            idx += 1

    
        if idx < len(node.keys) and node.keys[idx] == k:
            if node.leaf:
                self._log(f"[DELETE] Chave {k} encontrada em folha {node.keys}, removendo.")
                node.keys.pop(idx)
            else:
                self._log(f"[DELETE] Chave {k} encontrada em nó interno {node.keys}.")
                if len(node.children[idx].keys) >= t:
                    pred = self._get_pred(node, idx)
                    self._log(f"[DELETE] Usando predecessor {pred} da subárvore esquerda.")
                    node.keys[idx] = pred
                    self._delete_internal(node.children[idx], pred)
                elif len(node.children[idx+1].keys) >= t:
                    succ = self._get_succ(node, idx)
                    self._log(f"[DELETE] Usando sucessor {succ} da subárvore direita.")
                    node.keys[idx] = succ
                    self._delete_internal(node.children[idx+1], succ)
                else:
                    self._log(f"[DELETE] Ambos os filhos têm poucas chaves, fazendo merge para remover {k}.")
                    child = self._merge(node, idx)
                    self._delete_internal(child, k)
        else:
            
            if node.leaf:
                self._log(f"[DELETE] Chave {k} não encontrada: nó folha {node.keys}.")
                return  

            child = node.children[idx]
            self._log(f"[DELETE] Descendo para filho {idx} do nó {node.keys} (filho={child.keys})")

         
            if len(child.keys) < t:
                self._log(f"[DELETE] Filho {idx} está fraco ({child.keys}), "
                          "tentando emprestar ou mesclar.")
                if idx > 0 and len(node.children[idx-1].keys) >= t:
                    self._borrow_from_prev(node, idx)
                elif idx < len(node.children)-1 and len(node.children[idx+1].keys) >= t:
                    self._borrow_from_next(node, idx)
                else:
                    if idx < len(node.children)-1:
                        child = self._merge(node, idx)
                    else:
                        child = self._merge(node, idx-1)
                        idx -= 1
            self._delete_internal(child, k)

    
    def traverse(self, node=None):
        if node is None:
            node = self.root
        res = []
        i = 0
        for i in range(len(node.keys)):
            if not node.leaf:
                res.extend(self.traverse(node.children[i]))
            res.append(node.keys[i])
        if not node.leaf:
            res.extend(self.traverse(node.children[i+1]))
        return res



if __name__ == "__main__":
    bt = BTree234(debug=True)  # NOVO: ativa os logs
    valores = [20, 15, 25, 10, 5, 1, 30, 40, 50, 60,
               70, 80, 90, 100, 17, 16, 18, 19, 21, 22, 23]

    for v in valores:
        print(f"\n=== Inserindo {v} ===")
        bt.insert(v)
        print("Árvore (in-ordem):", bt.traverse())

    print("\n=== Depois de todas as inserções ===")
    print("Percurso (in-ordem lógico):", bt.traverse())
    print("Busca(25):", bt.search(25) is not None)

    print("\n=== Deleção de 20 ===")
    bt.delete(20)
    print("Árvore (in-ordem):", bt.traverse())

    print("\n=== Deleção de 15 ===")
    bt.delete(15)
    print("Árvore (in-ordem):", bt.traverse())

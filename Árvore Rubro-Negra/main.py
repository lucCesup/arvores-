from enum import Enum

class Color(Enum):
    RED = 0
    BLACK = 1

class RBNode:
    def __init__(self, key=None, color=Color.BLACK, left=None, right=None, parent=None):
        self.key = key
        self.color = color
        self.left = left
        self.right = right
        self.parent = parent


class RedBlackTree:
    def __init__(self, debug=False):
      
        self.NIL = RBNode()  
        self.root = self.NIL
        self.debug = debug

   
    def _log(self, msg):
        if self.debug:
            print(msg)

   
    def _left_rotate(self, x):
        self._log(f"[ROTAÇÃO] Left-rotate em {x.key}")
        y = x.right
        x.right = y.left
        if y.left != self.NIL:
            y.left.parent = x
        y.parent = x.parent
        if x.parent is None:
            self.root = y
        elif x == x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        y.left = x
        x.parent = y

    def _right_rotate(self, y):
        self._log(f"[ROTAÇÃO] Right-rotate em {y.key}")
        x = y.left
        y.left = x.right
        if x.right != self.NIL:
            x.right.parent = y
        x.parent = y.parent
        if y.parent is None:
            self.root = x
        elif y == y.parent.right:
            y.parent.right = x
        else:
            y.parent.left = x
        x.right = y
        y.parent = x

   
    def insert(self, key):
        self._log(f"\n=== INSERINDO {key} ===")
       
        node = RBNode(key=key, color=Color.RED, left=self.NIL, right=self.NIL)
        y = None
        x = self.root

       
        while x != self.NIL:
            y = x
            if node.key < x.key:
                x = x.left
            else:  
                x = x.right

        node.parent = y
        if y is None:
            self.root = node
        elif node.key < y.key:
            y.left = node
        else:
            y.right = node

        
        if node.parent is None:
            node.color = Color.BLACK
            self._log(f"[INSERT] {key} virou raiz, pintando de preto.")
            return

        if node.parent.parent is None:
            self._log(f"[INSERT] {key} inserido, pai sem avô (sem necessidade de fix).")
            return

        self._log(f"[INSERT] Chamando _insert_fix para {key}")
        self._insert_fix(node)
        self._log(f"[INSERT] Finalizado _insert_fix para {key}")

    def _insert_fix(self, k):
        while k.parent and k.parent.color == Color.RED:
            if k.parent == k.parent.parent.left:
                u = k.parent.parent.right 
                if u.color == Color.RED:
                    self._log("[INSERT FIX] Caso 1: tio vermelho (recolorir).")
                    
                    u.color = Color.BLACK
                    k.parent.color = Color.BLACK
                    k.parent.parent.color = Color.RED
                    k = k.parent.parent
                else:
                    if k == k.parent.right:
                        self._log("[INSERT FIX] Caso 2: curva esquerda-direita (left-rotate no pai).")
                        
                        k = k.parent
                        self._left_rotate(k)
                    self._log("[INSERT FIX] Caso 3: linha esquerda-esquerda (right-rotate no avô).")
                    
                    k.parent.color = Color.BLACK
                    k.parent.parent.color = Color.RED
                    self._right_rotate(k.parent.parent)
            else:
                
                u = k.parent.parent.left
                if u.color == Color.RED:
                    self._log("[INSERT FIX] Caso 1 espelhado: tio vermelho (recolorir).")
                    u.color = Color.BLACK
                    k.parent.color = Color.BLACK
                    k.parent.parent.color = Color.RED
                    k = k.parent.parent
                else:
                    if k == k.parent.left:
                        self._log("[INSERT FIX] Caso 2 espelhado: curva direita-esquerda (right-rotate no pai).")
                        k = k.parent
                        self._right_rotate(k)
                    self._log("[INSERT FIX] Caso 3 espelhado: linha direita-direita (left-rotate no avô).")
                    k.parent.color = Color.BLACK
                    k.parent.parent.color = Color.RED
                    self._left_rotate(k.parent.parent)

            if k == self.root:
                break
        self.root.color = Color.BLACK

    
    def search_node(self, key):
        cur = self.root
        while cur != self.NIL:
            if key == cur.key:
                return cur
            elif key < cur.key:
                cur = cur.left
            else:
                cur = cur.right
        return None

    def search(self, key):
        return self.search_node(key) is not None

   
    def _transplant(self, u, v):
        if u.parent is None:
            self.root = v
        elif u == u.parent.left:
            u.parent.left = v
        else:
            u.parent.right = v
        v.parent = u.parent

    def _minimum(self, node):
        while node.left != self.NIL:
            node = node.left
        return node

    def delete(self, key):
        self._log(f"\n=== DELETANDO {key} ===")
        
        z = self.search_node(key)
        if z is None:
            self._log(f"[DELETE] Chave {key} não encontrada, nada a remover.")
            return False

        y = z
        y_original_color = y.color

        if z.left == self.NIL:
            self._log(f"[DELETE] Nó {z.key} tem no máximo filho direito.")
            x = z.right
            self._transplant(z, z.right)
        elif z.right == self.NIL:
            self._log(f"[DELETE] Nó {z.key} tem no máximo filho esquerdo.")
            x = z.left
            self._transplant(z, z.left)
        else:
            self._log(f"[DELETE] Nó {z.key} tem dois filhos, usando sucessor.")
            y = self._minimum(z.right)
            self._log(f"[DELETE] Sucessor de {z.key} é {y.key}.")
            y_original_color = y.color
            x = y.right
            if y.parent == z:
                x.parent = y
            else:
                self._transplant(y, y.right)
                y.right = z.right
                y.right.parent = y
            self._transplant(z, y)
            y.left = z.left
            y.left.parent = y
            y.color = z.color

        if y_original_color == Color.BLACK:
            self._log("[DELETE FIX] Nó removido era preto, iniciando _delete_fix.")
            self._delete_fix(x)
            self._log(f"[DELETE FIX] Finalizado _delete_fix para chave {key}.")
        else:
            self._log("[DELETE FIX] Nó removido era vermelho, não precisa ajustar cores.")

        return True

    def _delete_fix(self, x):
        while x != self.root and x.color == Color.BLACK:
            if x == x.parent.left:
                w = x.parent.right
                if w.color == Color.RED:
                    self._log("[DELETE FIX] Caso 1: irmão vermelho (left-rotate no pai).")
                    w.color = Color.BLACK
                    x.parent.color = Color.RED
                    self._left_rotate(x.parent)
                    w = x.parent.right
                if w.left.color == Color.BLACK and w.right.color == Color.BLACK:
                    self._log("[DELETE FIX] Caso 2: irmão preto com filhos pretos (recolorir irmão).")
                    w.color = Color.RED
                    x = x.parent
                else:
                    if w.right.color == Color.BLACK:
                        self._log("[DELETE FIX] Caso 3: irmão preto, filho esquerdo vermelho (right-rotate no irmão).")
                        w.left.color = Color.BLACK
                        w.color = Color.RED
                        self._right_rotate(w)
                        w = x.parent.right
                    self._log("[DELETE FIX] Caso 4: irmão preto, filho direito vermelho (left-rotate no pai).")
                    w.color = x.parent.color
                    x.parent.color = Color.BLACK
                    w.right.color = Color.BLACK
                    self._left_rotate(x.parent)
                    x = self.root
            else:
                w = x.parent.left
                if w.color == Color.RED:
                    self._log("[DELETE FIX] (espelhado) Caso 1: irmão vermelho (right-rotate no pai).")
                    w.color = Color.BLACK
                    x.parent.color = Color.RED
                    self._right_rotate(x.parent)
                    w = x.parent.left
                if w.right.color == Color.BLACK and w.left.color == Color.BLACK:
                    self._log("[DELETE FIX] (espelhado) Caso 2: irmão preto com filhos pretos (recolorir irmão).")
                    w.color = Color.RED
                    x = x.parent
                else:
                    if w.left.color == Color.BLACK:
                        self._log("[DELETE FIX] (espelhado) Caso 3: irmão preto, filho direito vermelho (left-rotate no irmão).")
                        w.right.color = Color.BLACK
                        w.color = Color.RED
                        self._left_rotate(w)
                        w = x.parent.left
                    self._log("[DELETE FIX] (espelhado) Caso 4: irmão preto, filho esquerdo vermelho (right-rotate no pai).")
                    w.color = x.parent.color
                    x.parent.color = Color.BLACK
                    w.left.color = Color.BLACK
                    self._right_rotate(x.parent)
                    x = self.root
        x.color = Color.BLACK

   
    def inorder(self, node=None, res=None):
        if res is None:
            res = []
        if node is None:
            node = self.root
        if node != self.NIL:
            self.inorder(node.left, res)
            res.append(node.key)
            self.inorder(node.right, res)
        return res


if __name__ == "__main__":
  
    tree = RedBlackTree(debug=True)

    valores = [20, 15, 25, 10, 5, 1, 30, 40, 50, 60,
               70, 80, 90, 100, 17, 16, 18, 19, 21, 22, 23]

    for v in valores:
        tree.insert(v)

    print("\nIn-ordem:", tree.inorder())
    print("Busca(25):", tree.search(25))
    print("Busca(99):", tree.search(99))

    tree.delete(20)
    tree.delete(15)
    print("Depois de deletar 20 e 15:", tree.inorder())

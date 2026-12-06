import hashlib
from bisect import bisect_left as bl, bisect_right as br

length_hash = 32

def hashing(in_data):
    return hashlib.sha256(in_data).digest()

initial_hash = hashing(bytes([2]) + b"initial")

def key_b(k):
    return k.to_bytes(8, "big", signed=True)
def item_hash(k,v):
    return hashing(b"\x00" + key_b(k) + v.encode("utf-8"))
def child_entry_hash(sep, child_hash):
    if sep is None:
        d = b"\x02" + b"\x00" + child_hash
    else:
        d = b"\x02" + b"\x01" + key_b(sep) + child_hash
    return hashing(d)
def combined_hash(current_hashes):
    return hashing(b"\x01" + b"".join(current_hashes))

class verification_object(Exception):
    pass

# Tree 

class internal_node:
    def __init__(self,l):
        self.l = l
        self.k = []
        self.v = []
        self.current_hashes = []
        self.child_nodes = []
        self.merkle_levels = None
        self.hash = initial_hash

class Auth_BTree:
    def __init__(self, outer_fanout, inner_fanout):
        if outer_fanout <3:
            raise ValueError("The outer fanout should be atleast 3")
        if inner_fanout <2:
            raise ValueError("The inner fanout should be atleast 2")
        self.outer_fanout = outer_fanout
        self.inner_fanout = inner_fanout
        self.rootnode = internal_node(True)
        self.size_record = 0
    def tree_hash(self):
        return self.rootnode.hash
# Hashing
    def hashes_collect(self, node):
        if node.l:
            return list(node.current_hashes)
        current_hashes = []
        for i, c in enumerate(node.child_nodes):
            if i == 0:
                sep = None
            else:
                sep = node.k[i - 1]
            current_hashes.append(child_entry_hash(sep, c.hash))
        return current_hashes        
    def get_entry_hash(self, node, i):
        if node.l:
            return node.current_hashes[i]
        c = node.child_nodes[i]
        if i == 0:
            sep = None
        else:
            sep = node.k[i - 1]
        return child_entry_hash(sep, c.hash)
        
    def build_Merkle_levels(self, current_hashes):
        merkle_hashes = list(current_hashes)
        merkle_levels = [list(merkle_hashes)]
        while True:
            result_hashes = []
            for i in range(0, len(merkle_hashes), self.inner_fanout):
                hash_group = merkle_hashes[i:i + self.inner_fanout]
                result_hash = combined_hash(hash_group)
                result_hashes.append(result_hash)
            merkle_hashes = result_hashes
            merkle_levels.append(merkle_hashes)
            if len(merkle_hashes) == 1:
                break
        return merkle_levels    
    def rebuild_Merkle(self, node):
        record_hashes = self.hashes_collect(node)
        if len(record_hashes) == 0:
            node.merkle_levels = None
            node.hash = initial_hash
        else:
            node.merkle_levels = self.build_Merkle_levels(record_hashes)
            node.hash = node.merkle_levels[-1][0]
    def Merkle_refresh_path(self, node, i):
        merkle_levels = node.merkle_levels 
        inner_fanout = self.inner_fanout
        if merkle_levels is None:
            raise ValueError (" The Merkle Tree hadnt been built yet")
        if i < 0 or i >= len(merkle_levels[0]):
            raise IndexError(" Its an invalid hash index")
        merkle_levels[0][i] = self.get_entry_hash(node, i)
        entry_index = i
        for i in range(len(merkle_levels) -1):
            parent_position = entry_index // inner_fanout
            s = parent_position * inner_fanout
            e = s + inner_fanout
            merkle_levels[i + 1][parent_position] = combined_hash(merkle_levels[i][s:e])
            entry_index = parent_position
        node.hash = merkle_levels[-1][0]
# inserting 
    def insert_item(self, k, v):
        r = self.insert_item_r(self.rootnode, k, v)
        if r:
            s, right = r
            n = internal_node(False)
            n.k = [s]
            n.child_nodes = [self.rootnode, right]
            self.rebuild_Merkle(n)
            self.rootnode = n
        self.size_record += 1
    def insert_item_r(self, node, k, v):
        if node.l:
            i = bl(node.k, k)
            if i < len(node.k) and node.k[i] == k:
                raise KeyError(f"The key {k} is duplicate")
            node.k.insert(i, k)
            node.v.insert(i, v)
            node.current_hashes.insert(i, item_hash(k,v))
            if len(node.k) > self.outer_fanout:
                m = len(node.k) // 2
                r = internal_node(True)
                r.k, node.k = node.k[m:], node.k[:m]
                r.v, node.v = node.v[m:], node.v[:m]
                r.current_hashes, node.current_hashes = (node.current_hashes[m:], node.current_hashes[:m])
                self.rebuild_Merkle(node)
                self.rebuild_Merkle(r)
                return r.k[0], r

        else:
            i =br(node.k, k)
            r = self.insert_item_r(node.child_nodes[i], k, v)
            if r:
                s, right = r
                node.k.insert(i, s)
                node.child_nodes.insert(i + 1, right)
            if len(node.child_nodes) > self.outer_fanout:
                m = len(node.child_nodes) // 2
                s = node.k[m - 1]
                r = internal_node(False)
                r.child_nodes, node.child_nodes = (node.child_nodes[m:], node.child_nodes[:m])
                r.k, node.k = (node.k[m:], node.k[:m - 1])
                self.rebuild_Merkle(node)
                self.rebuild_Merkle(r)
                return s, r
        self.rebuild_Merkle(node)
        return None    
# updating    
    def update_item(self, k, nv):
        p = []
        node =self.rootnode
        while not node.l:
            i = br(node.k, k)
            p.append((node, i))
            node = node.child_nodes[i]
        j = bl(node.k, k)
        if j == len(node.k) or node.k[j] != k:
            raise KeyError(f"The key {k} you have provided is not found")
        node.v[j] = nv
        node.current_hashes[j] = item_hash(k, nv)
        self.rebuild_Merkle(node)
        for parent_node, i in reversed(p):
            self.Merkle_refresh_path(parent_node, i)
# reading a record
    def read_item(self, k):
        node = self.rootnode
        while not node.l:
            i = br(node.k, k)
            node = node.child_nodes[i]
        j = bl(node.k, k)
        if j < len(node.k) and node.k[j] == k:
            return node.v[j]
        else:
            return None
# reading a record and verifying the record using verification object
    def read_VO(self, k):
        r, vo = self.read_range_items(k, k)
        if r:
            v = r[0][1]
        else:
            v = None
        return v, vo
    def read_range_items(self, lower, upper):
        if lower > upper:
            raise ValueError("the lower key must be lesser than or equal to upper")
        if self.size_record == 0:
            return [], ("No records found",)
        x = self.pred_item(self.rootnode, lower)
        y = self.succ_item(self.rootnode, upper)
        output = []
        vo = self.range_VO(self.rootnode, x, y, lower, upper, output)
        return output, vo
    def pred_item(self, node, lower):
        if node.l:
            j = bl(node.k, lower)
            return node.k[j - 1] if j > 0 else None
        for i in range(br(node.k, lower), -1, -1):
            x = self.pred_item(node.child_nodes[i], lower)
            if x is not None:
                return x
        return None
    def succ_item(self, node, upper):
        if node.l:
            j = br(node.k, upper)
            return node.k[j] if j < len(node.k) else None
        for i in range(br(node.k, upper), len(node.child_nodes)):
            x = self.succ_item(node.child_nodes[i], upper)
            if x is not None:
                return x
        return None    
    def range_VO(self, node, x, y, lo, up, r):
        if node.l:
            items = []
            for i, k in enumerate(node.k):
                items.append(("r", k, node.v[i]))
                if lo <= k <= up:
                    r.append((k, node.v[i]))
        else:
            items = []
            for i, c in enumerate(node.child_nodes):
                vo = self.range_VO(c, x, y, lo, up, r)
                if i == 0:
                    sep = None
                else:
                    sep = node.k[i - 1]
                items.append(("c", sep, vo))                             
        return self.Merkle_VO(node, items)

    def Merkle_VO(self, node, items):
        ml = node.merkle_levels
        fo = self.inner_fanout
        if ml is None:
            raise ValueError("The Merkle Tree is not yet constructed")
        items_inc = [[it is not None for it in items]]
        for i in range(len(ml) - 1):
            p = items_inc[-1]
            items_inc.append([ any(p[g * fo:(g+1) * fo]) for g in range(len(ml[i + 1]))])
        def recurcive(i, j):
            if i == 0:
                if items[j] is not None:
                    return items[j]
                return ("h", ml[0][j])
            if not items_inc[i][j]:
                return ("h", ml[i][j])
            return ("g", [recurcive(i - 1, n) for n in range(j * fo, min((j + 1) * fo, len(ml[i - 1])))])
        
        return recurcive(len(ml) - 1, 0)
    def items_sort(self):
        result = []
        def collect_items(i):
            if i.l:
                result.extend(zip(i.k, i.v))
            else:
                for j in i.child_nodes:
                    collect_items(j)
        collect_items(self.rootnode)
        return result
    def check_B_Merkle(self):
        leaf_depths = set()
        def collect_items(n, lo, up, dep):
            assert n.k == sorted(n.k)
            if n.l:
                assert len(n.k) <= self.outer_fanout
                assert len(n.k) == len(n.v) == len(n.current_hashes)
                leaf_depths.add(dep)
                exp_hashes = [item_hash(k, v) for k, v in zip(n.k, n.v)]
                assert n.current_hashes == exp_hashes
            else:
                assert len(n.child_nodes) == len(n.k) + 1
                assert len(n.child_nodes) <= self.outer_fanout
                for i in range(1, len(n.child_nodes)):
                    c = n.child_nodes[i]
                    while not c.l:
                        c = c.child_nodes[0]
                    assert n.k[i - 1] == c.k[0]            
                for i, j in enumerate(n.child_nodes):
                    child_lower = n.k[i - 1] if i > 0 else lo
                    child_upper = n.k[i] if i < len(n.k) else up
                    collect_items(j, child_lower, child_upper, dep +1)
            node_hashes = self.hashes_collect(n)
            if node_hashes:
                exp_levels = self.build_Merkle_levels(node_hashes)
                exp_hash = exp_levels[-1][0]
            else:
                exp_hash = initial_hash
            assert n.hash == exp_hash
        collect_items(self.rootnode, None, None, 0)
        assert len(leaf_depths) == 1
        record_list =self.items_sort()
        record_keys = [k for k, v in record_list]
        assert record_keys == sorted(record_keys)
        assert len(record_list) == self.size_record
        return True
    
    def tree_display(self):
        tree_out = []
        def dis_nodes(n, dep):
            type_node = "L" if n.l else "I"
            b = n.k if n.l else f"separator={n.k}"
            tree_out.append( f"{'     ' * dep} {type_node} {b}  #{n.hash.hex()[:8]}")
            if not n.l:
                for i in n.child_nodes:
                    dis_nodes(i, dep + 1)
        dis_nodes(self.rootnode, 0)
        return "\n".join(tree_out)

# evaluations

def evaluate_VO(voe, vo_tokens):
    try:
        if not isinstance(voe, (tuple, list)) or len(voe) == 0:
            raise verification_object("the malformed verification object element")
        x = voe[0]
        if x == "h":
            if len(voe) != 2:
                raise verification_object("The malformed hash element")
            if not isinstance(voe[1], bytes) or len(voe[1]) != length_hash:
                raise verification_object("this is a bad hash element")
            vo_tokens.append(("H", ))
            return voe[1]
        if x == "r":
            if len(voe) != 3:
                raise verification_object("the record element is malformed")
            vo_tokens.append(("R", voe[1], voe[2]))
            return item_hash(voe[1], voe[2])
        if x == "c":
            if len(voe) != 3:
                raise verification_object("The child Proof element is malformed")
            sep = voe[1]
            if sep is not None and not isinstance(sep, int):
                raise verification_object("The Separator key is invalid")
            child_hash = evaluate_VO(voe[2], vo_tokens)
            return child_entry_hash(sep, child_hash)
        if x == "g":
            if len(voe) != 2 or not isinstance(voe[1], (tuple, list)):
                raise verification_object("The group element is malformed")
            return combined_hash([evaluate_VO(i, vo_tokens) for i in voe[1]])
    except verification_object:
        raise
    except Exception as exe:
        raise verification_object(f"the malformed verfication object is: {exe}")
    raise verification_object("The verification object is unknown")


def verify_range_MerkleBTree(vo, lo, up, exp_root):
    if lo > up:
        raise ValueError("The lower key cant be greater than the upper key")  
    if vo == ("No records found",):
        if exp_root != initial_hash:
            raise verification_object("The empty tree verification object does not macth expected root hash")
        return []
    vot = []
    if evaluate_VO(vo, vot) != exp_root:
        raise verification_object("There is a root hash mismatch")
    ex_records = [(i, temp[1], temp[2]) for i, temp in enumerate(vot) if temp[0] == "R" ]
    if not ex_records:
        raise verification_object("There are no records revealed")
    ex_keys = [temp[1] for temp in ex_records]
    if any(x >= y for x, y in zip(ex_keys, ex_keys[1:])):
        raise verification_object("The Keys are not strictly increasing")
    if any(temp[0] == "H" for temp in vot):
        raise verification_object("The Verification object(proof) contains hidden records")
    res = []
    for temp in ex_records:
        k = temp[1]
        v = temp[2]
        if lo <= k <= up:
            res.append((k, v))
    return res

def verify_read_item(k, v, vo, exp_root):
    r = verify_range_MerkleBTree(vo, k, k, exp_root)
    if v is None:
        exp = []
    else:
        exp = [(k, v)]
    if r != exp:
        raise verification_object("The returned value doesnt match the verification object")
    return True

def verficationobject_size(i):
    if i == ("No records found",):
            return 1
    if i[0] == "h":
            return 1 + length_hash
    if i[0] == "r":
            return 1 + 8 + len(i[2].encode("utf-8"))
    if i[0] == "c":
            separator_size = 1 if i[1] is None else 1 + 8
            return 1 + separator_size + verficationobject_size(i[2])
    if i[0] == "g":
            return 1 + sum(verficationobject_size(j) for j in i[1])
    raise ValueError("Its an Unknown verification object element")    


class MerkleBTree(Auth_BTree):
    def __init__(self, outer_fanout=8):
        super().__init__(outer_fanout, outer_fanout)
class EmbeddedMBTree(Auth_BTree):
    def __init__(self, outer_fanout=8, inner_fanout=2):
        super().__init__(outer_fanout,inner_fanout)

# implemntation of the Toy example 

toy_records_example = [
    (5, "Car"),
    (12, "Jeep"),
    (19, "Barbie"),
    (27, "Tractor"),
    (34, "Bus"),
    (46, "Truck"),
    (53, "Train"),
    (68, "Bicycle"),
    (75, "Aeroplane"),
    (89, "Helicopter"),
    (97, "Doll"),
    (108, "Teddy Bear"),
    (124, "Robot"),
    (139, "Ball"),
    (153, "Puzzle"),
    (170, "Toy Dinosaur")]

def tampering_verficationobject(vo):
    import copy
    c = copy.deepcopy(vo)
    co = [False]
    def tamp_vo(i):
        if i[0] == "r" and not co[0]:
                    co[0] = True
                    return ("r", i[1], "The Record is Tampered")
        if i[0] == "g":
                    return ("g", [tamp_vo(j) for j in i[1]])
        if i[0] == "c":
                    return ("c", i[1], tamp_vo(i[2]))
        return i
    res = tamp_vo(c)
    if not co[0]:
            raise ValueError("The verification object does not contain any record to tamper with")
    return res            

def build_toy_mb_emb(outer_fanout=4, inner_fanout=2):
    mb = MerkleBTree(outer_fanout=outer_fanout)
    emb = EmbeddedMBTree(outer_fanout=outer_fanout, inner_fanout=inner_fanout)
    for k ,v in toy_records_example:
        mb.insert_item(k, v)
        emb.insert_item(k, v)
        assert mb.items_sort() == emb.items_sort(), "The MB and EMB record mismatch after insertion"
        assert mb.check_B_Merkle() and emb.check_B_Merkle()
    return mb, emb

def testing_mb_emb():
    mb, emb = build_toy_mb_emb()
    assert len(toy_records_example) == 16
    assert mb.items_sort() == emb.items_sort()
    ranges_items = [
        (31, 121),
        (5, 5),
        (6, 11),
        (276, 300),
        (0, 300),
        (12, 170),
        (13, 153),
        (50, 200)
    ]
    for i in(mb, emb):
        for lo, up in ranges_items:
            trusted_root = i.tree_hash()
            records, vo = i.read_range_items(lo, up)
            ver_records = verify_range_MerkleBTree(vo, lo, up, trusted_root)
            assert ver_records == records
            for k, expected in [(89, "Helicopter"), (6, None), (276, None)]:
                trusted_root = i.tree_hash()
                value, vo = i.read_VO(k)
                assert value == expected
                assert verify_read_item(k, value, vo, trusted_root)
            trusted_root = i.tree_hash()
            value, vo = i.read_VO(89)
            assert value == "Helicopter"
            try:
                verify_read_item(89, "forged_toy", vo, trusted_root)
            except verification_object:
                print("Modified record correctly rejected")
            else:
                raise AssertionError("Tampered record value was accepted")
            tampered_vo = tampering_verficationobject(vo)
            try:
                verify_range_MerkleBTree(tampered_vo, 89, 89, trusted_root)
            except verification_object:
                print("Tampered proof correctly rejected")
            else:
                raise AssertionError("Tampered verification object was accepted")                                   
    o_mb_root = mb.tree_hash()
    o_emb_root = emb.tree_hash()
    mb.update_item(89, "Lego")
    emb.update_item(89, "Lego")
    assert mb.tree_hash() != o_mb_root
    assert emb.tree_hash() != o_emb_root
    for i in (mb, emb):
        trusted_root = i.tree_hash()
        v, vo = i.read_VO(89)
        assert v == "Lego"
        assert verify_read_item(89, v, vo, trusted_root)        
    return True

def avg_executiontime(op, rep):
    import time
    t = []
    r = None
    for i in range(rep):
        s = time.perf_counter()
        r = op()
        t.append((time.perf_counter() - s) * 1000.0)
    return sum(t) / len(t), r
def testing_results_mb_emb(rep=150):
    if rep <1:
        raise ValueError("The repeatation count must be atleast one")
    output = []
    for i, j in (("Results of MB-Tree", lambda: MerkleBTree(outer_fanout=4)), ("Results of EMB-Tree", lambda: EmbeddedMBTree(outer_fanout=4, inner_fanout=2))):
        def insert_all_items():
            tr = j()
            for k, v in toy_records_example:
                tr.insert_item(k, v)
            return tr
        insertion_time, t = avg_executiontime(insert_all_items, rep)
        t.check_B_Merkle()        
        read_time, read_result = avg_executiontime(lambda: t.read_item(89), rep)
        point_value, pp = t.read_VO(89)
        proof_generation_time, pp = avg_executiontime(lambda: t.read_VO(89)[1], rep)
        trusted_root = t.tree_hash()
        verfication_time, vr = avg_executiontime(lambda: verify_read_item(89, point_value, pp, trusted_root), rep)
        avg_range_time, rr = avg_executiontime(lambda: t.read_range_items(31, 185), rep)
        range_records, rp = rr
        trusted_root = t.tree_hash()
        range_verfication_time, rvr = avg_executiontime(lambda: verify_range_MerkleBTree(rp, 31, 185, trusted_root), rep)
        update_t = j()
        for k, v in toy_records_example:
            update_t.insert_item(k, v)
        co = [0]
        def per_update():
            co[0] += 1
            update_t.update_item(89, f"Lego{co[0]}")  
        update_time, u = avg_executiontime(per_update, rep)               
        update_t.check_B_Merkle()
        output.append({
            "The Tree Name is": i,
            "Insertion Time for 16 records": insertion_time,
            "Read Time": read_time,
            "Proof Generation Time": proof_generation_time,
            "Verification Time": verfication_time,
            "Average Range Time": avg_range_time,
            "Update Time": update_time,
            "Proof (Verification Object) Size in bytes": verficationobject_size(pp),
            "Proof (Verification Object) range size in bytes": verficationobject_size(rp),
            "Number of records returned by range query": len(range_records),
            "Average Time required to verify a range proof": range_verfication_time,
        })
    return output


def main():
    import json
    print("Corectness Tests for MB Tree and EMB Tree")
    testing_mb_emb()
    print("\n All correctness tests for MB Tree and EMB Tree as passed")
    mb, emb = build_toy_mb_emb()
    print("\n 16 Key Toy DataSet")
    print("\n The Keys in the toy DataSet:", [k for k, v in toy_records_example])
    print("\n The 16 key toy dataset:")
    for k, v in toy_records_example:
        print(f"{k}\t{v}")
    print("Total Number of Reocrds in toy dataset:", len(toy_records_example))
    print("\n MB Tree Root Hash:", mb.tree_hash().hex())
    print("\n EMB Tree Root hash:", emb.tree_hash().hex())
    print("\n The MB Tree and EMB Tree use the same toy dataset:",
          mb.items_sort() == emb.items_sort()
          )
    print("\n Task Implementation with the required Results for Toy dataset")
    print(json.dumps(testing_results_mb_emb(), indent=3))
if __name__ == "__main__":
    main()



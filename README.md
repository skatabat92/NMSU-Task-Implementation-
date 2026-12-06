# NMSU-Task-Implementation-
Implemented MB Tree and EMB Tree based on SIGMOD 2006, June 27–29, 2006 Research Paper
**Dynamic Authenticated Index Structures for Outsourced Databases**

The main aim of the task is to implement paper’s MB-Tree and EMB-Tree in Python
The Python code implements and compares two authenticated index structures:
MB-Tree: Merkle B-tree
EMB-Tree: Embedded Merkle B-tree
As per the paper they both use Base structure: B+-tree
MB-Tree : basically it extends B+ tree by relating cryptographic hashes with its entries
EMB-tree: it also uses B+ tree as its external structure and embeds a Merkle B tree inside each external node

**The Objective of the Task:**
To implement and compares two authenticated index structures MB-Tree and EMB-Tree

**The Required Operations need to be performed **

The objective of the task is Inserting records, reading the records and updating or modifying the records from both the data structure MB-Tree and EMB-Tree
The DataSet which I used is toy dataset with 16 keys and they are monotonically increasing and they are not consecutive.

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
   
**Implementation Guidelines**

Coding Language and Modules used 

Python 3
hashlib – Hashing module: which generates the SHA-256 cryptographic hashes
bisect – Sorted-list module: It maintains sorted keys and finds insertion positions
time – Time-measurement module: This module measures the execution time
json – Data-formatting module: For displaying the benchmark results
copy – Object-copying module: This creates the copies of verification objects for tampering tests

The table below provides the core functions used in the python code 
<img width="1014" height="1260" alt="image" src="https://github.com/user-attachments/assets/616537ee-4bd3-4dba-b5e3-df349a4800b1" />

<img width="1402" height="414" alt="image" src="https://github.com/user-attachments/assets/b8162b65-7e3a-4adb-8be3-5b01d61e8024" />


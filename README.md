Task Implementation - New Mexico State University

Reference Paper used for the task:
Implemented MB Tree and EMB Tree based on SIGMOD 2006, June 27–29, 2006 Research Paper

**Dynamic Authenticated Index Structures for Outsourced Databases**

Implemented MB Tree and EMB Tree based on SIGMOD 2006, June 27–29, 2006 Research Paper

Objective of the Task:

The main aim of the task is to implement paper’s MB-Tree and EMB-Tree (authenticated data structures) in Python 
MB-Tree: Merkle B-tree
EMB-Tree: Embedded Merkle B-tree
As per the paper they both use Base structure: B+-tree
MB-Tree : basically it extends B+ tree by relating cryptographic hashes with its entries
EMB-tree: it also uses B+ tree as its external structure and embeds a Merkle B tree inside each external node
The Objective of the Task is to implement and compares two authenticated index structures MB-Tree and EMB-Tree
The aim of the task is Inserting records, reading the records and updating or modifying the records from both the data structure MB-Tree and EMB-Tree

DataSet:

The DataSet which I used is a toy dataset with 16 keys and they are monotonically increasing and they are not consecutive.

The Toy DataSet which i used in the code:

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

Implementation Guidelines:

Coding Language and Modules used 
Python 3
hashlib – Hashing module: which generates the SHA-256 cryptographic hashes
bisect – Sorted-list module: It maintains sorted keys and finds insertion positions
time – Time-measurement module: This module measures the execution time
json – Data-formatting module: For displaying the benchmark results
copy – Object-copying module: This creates the copies of verification objects for tampering tests

<img width="1448" height="974" alt="image" src="https://github.com/user-attachments/assets/09c7fd55-6c31-415c-bf02-34354bd485f4" />
<img width="1416" height="1106" alt="image" src="https://github.com/user-attachments/assets/64d8e07a-681f-4059-ab84-e9ba89d4e5f7" />
<img width="1348" height="450" alt="image" src="https://github.com/user-attachments/assets/6bfd6cae-1fa7-4637-ba41-d7186857cca0" />
<img width="1400" height="932" alt="image" src="https://github.com/user-attachments/assets/f8ab1223-77cf-4d05-916b-27e4baad7d57" />
Outer Fanout: – B+ tree fanout(the fanout of external B+ tree)
Inner Fanout: - Its Embedded Merkle tree fanout

The operations performed: 
Insert:
insert_item(key, value)
This inserts a new key,value record
It maintains sorted key ordering
It rejects duplicate keys
It performs leaf,internal node splits 
Read:
read_VO(key)
It searches for a key
It returns the requested value and verification object(proof)
It supports unsuccessful searches
Verifier reconstructs authentication hash and compares it against the trusted root.
Range Read
read_range_items(lower_key, upper_key)
It retrieves all the records present with the key range specified
It maintains sorted key ordering in the returned records
It generates range verification object(Proof) using range_VO()
verify_range_MerkleBTree() – range verification function 
Update
update_item(key, new_value)
It searches an already existing record using its associated key
It updates the old value with newly provided value of the provided key
It recalculates the affected Merkle hashes 
Experiments by using the code:
The code implements correctness tests(experiments) for both MB-Tree and EMB-Tree
It inserts all the 16 records of toy dataset 
Same records were used for both the trees
It implements B+ tree node splitting
It performs range query operations
It performs insert, update and read operations
The root hash changes after updates 
It rejects modified record values
It rejects tampered verification objects
<img width="1400" height="1232" alt="image" src="https://github.com/user-attachments/assets/3d11ed19-5408-4b17-89bb-c42c6856de52" />
<img width="1436" height="448" alt="image" src="https://github.com/user-attachments/assets/2663d01f-a41f-47fa-b364-fa579845ff23" />
I have tried to compare Both the Trees using Line graph marker 
The X-axis represents Performance Metrics( Insertion time (ms), Read time (ms),Update time (ms), Proof Generation time (ms),Verification time (ms),Range Query time (ms)
The Y-axis represents Execution Time in (milliseconds)
These results are based on one time running the code, the results are not constant, they change every time you run the code 
But the root hashes remains the same wherever you run and how many ever times you run
The reasons might be CPU Workload, OS scheduling,Memory allocation
<img width="1400" height="900" alt="image" src="https://github.com/user-attachments/assets/e583ad2a-5250-44f9-8bd8-182792c99bc5" />
<img width="1370" height="762" alt="image" src="https://github.com/user-attachments/assets/0ea7da1d-f985-4dbe-b199-05871b58260f" />
<img width="1402" height="816" alt="image" src="https://github.com/user-attachments/assets/8f3c2e84-b037-4d54-aaad-bbe6c9c45bd1" />
The results when i ran the code in google collab (Important take away the execution times change when ever i run the code
<img width="1530" height="1288" alt="image" src="https://github.com/user-attachments/assets/de9b8bc3-c7a9-4579-866a-14f3506de9bd" />
The output from the google collab( important take away, how many ever times i run the code the root hash remains same 
<img width="1384" height="1046" alt="image" src="https://github.com/user-attachments/assets/c3f39f48-f317-463b-88d0-6fdbdb83b2f7" />
Results when i ran the code in VS Code ( My Local Machine), Important take away the execution times change when ever i run the code
<img width="1320" height="1326" alt="image" src="https://github.com/user-attachments/assets/7b3d8862-a775-415d-baa3-413fcb5746e2" />
<img width="1468" height="872" alt="image" src="https://github.com/user-attachments/assets/60d5aa9d-2a33-47dc-9863-4559b7f56677" />
Steps to run the Python code:

Use Python 3
Same code to perform all the experiments done using the same file
Used VSCode and Google Collab
Run this command to check the results  python3 task.n.py

Executing the code:
Run python3 task.n.py
Basically the code executes the correctness tests, builds both MB-Tree and EMB-Tree, displays the toy data set used and root hashes of both the trees, prints the results for both the trees
The implementation Limitations:
The toy dataset is basically maintained in memory and is not connected with the external database as per the paper
The deletion of the record is not implemented 

Conclusion of the task:
The code implements the MB Tree and EMB Tree based on the sigmoid paper
Both the trees supports insertion, reading updating, range queries, proof generation and proof verification 
The correctness tests tells that modified records, tampered verification objects are rejected when they are checked against the trusted root hash
The results compares both the authenticated data structures(MB Tree and EMB Tree) using the same 16 toy record dataset, SHA-256 hashing, given fanout values 
Finally, the EMB Tree performs better when compared with MB Tree based on the results 
Important take away – The execution times changed when ever i run the code and whatever machine i run on but root hashes of both the authenticated data structures MB Tree and EMB Tree remained same 



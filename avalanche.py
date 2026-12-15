from myhash import sha256,bit_difference
pairs=[("Alice->Bob:30","Alice->Bob:31"),("abc","abd"),("hello","Hello"),]
for a,b in pairs:
    ha,hb=sha256(a),sha256(b)
    diff=bit_difference(ha,hb)
    print("'{}'->{}".format(a,ha))
    print("'{}'->{}".format(b,hb))
    print("Changed bits:{} of 256 ({:.1f}%)\n".format(diff,diff*100/256))

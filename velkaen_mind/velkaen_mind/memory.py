#!/usr/bin/env python3
import rclpy, sqlite3, os, time
import numpy as np
from rclpy.node import Node
from velkaen_msgs.srv import MemoryQuery, MemoryWrite
from velkaen_msgs.msg import MemoryItem
from sklearn.feature_extraction.text import TfidfVectorizer

DB = os.path.expanduser("~/.velkaen/memory.db")

class Memory(Node):
    def __init__(self):
        super().__init__('memory')
        os.makedirs(os.path.dirname(DB), exist_ok=True)
        self.conn = sqlite3.connect(DB)
        self.conn.execute("""CREATE TABLE IF NOT EXISTS memory(
            ts REAL, kind TEXT, text TEXT, ref TEXT
        )""")
        self.srv_q = self.create_service(MemoryQuery, 'memory/query', self.handle_query)
        self.srv_w = self.create_service(MemoryWrite, 'memory/write', self.handle_write)
        self.get_logger().info("Memory ready")

    def handle_write(self, req: MemoryWrite.Request, resp: MemoryWrite.Response):
        self.conn.execute("INSERT INTO memory VALUES (?,?,?,?)", 
                          (time.time(), req.item.kind, req.item.text, req.item.ref))
        self.conn.commit()
        resp.ok = True
        return resp

    def handle_query(self, req: MemoryQuery.Request, resp: MemoryQuery.Response):
        rows = self.conn.execute("SELECT ts, kind, text, ref FROM memory ORDER BY ts DESC LIMIT 200").fetchall()
        corpus = [r[2] for r in rows]
        if not corpus:
            resp.results = []
            return resp
        vect = TfidfVectorizer().fit(corpus+[req.query])
        vecs = vect.transform(corpus)
        q = vect.transform([req.query]).toarray()[0]
        sims = (vecs @ q).toarray().ravel()
        topk = np.argsort(-sims)[:5]
        out = []
        for i in topk:
            ts, kind, text, ref = rows[i]
            m = MemoryItem()
            m.kind, m.text, m.ref = kind, text, ref
            # stamp not stored, set now:
            m.stamp = self.get_clock().now().to_msg()
            out.append(m)
        resp.results = out
        return resp

def main():
    rclpy.init()
    node = Memory()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

import os
import yaml
from pymongo import MongoClient
from bson import ObjectId
from bson.json_util import dumps

# Thông tin MongoDB
MONGO_URI = "mongodb://192.168.29.128:27017/?replicaSet=rs0"
DB_NAME = "open5gs"
COLLECTION_NAME = "subscribers"

# Thư mục lưu file UE config
OUTPUT_DIR = "/home/truc/UERANSIM/config"

# Mẫu cấu hình UE
def create_ue_config(sim_data):
    return {
        "supi": f"imsi-{sim_data['imsi']}",
        "mcc": sim_data['imsi'][0:3],
        "mnc": sim_data['imsi'][3:5],
        "protectionScheme": 0,
        "homeNetworkPublicKey": "5a8d38864820197c3394b92613b20b91633cbd897119273bf8e4a6f4eec0a650",
        "homeNetworkPublicKeyId": 1,
        "routingIndicator": "0000",
        "key": sim_data["security"]["k"],
        "op": sim_data["security"]["opc"] if sim_data["security"]["opc"] else sim_data["security"]["op"],
        "opType": "OPC" if sim_data["security"]["opc"] else "OP",
        "amf": sim_data["security"]["amf"],
        "imei": "356938035643803",
        "imeiSv": "4370816125816153",
        "tunNetmask": "255.255.255.0",
        "gnbSearchList": ["192.168.29.129"],
        "uacAic": {"mps": False, "mcs": False},
        "uacAcc": {
            "normalClass": 0,
            "class11": False, "class12": False, "class13": False,
            "class14": False, "class15": False
        },
        "sessions": [
            {
                "type": "IPv4",
                "apn": "internet",
                "slice": {"sst": sim_data["slice"][0]["sst"]}
            }
        ],
        "configured-nssai": [{"sst": sim_data["slice"][0]["sst"]}],
        "default-nssai": [{"sst": sim_data["slice"][0]["sst"]}],
        "integrity": {"IA1": True, "IA2": True, "IA3": True},
        "ciphering": {"EA1": True, "EA2": True, "EA3": True},
        "integrityMaxRate": {"uplink": "full", "downlink": "full"}
    }

def main():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    print("🔍 Đang theo dõi MongoDB để tạo file UE config tự động...")

    # Sử dụng change stream để theo dõi insert
    with collection.watch([{"$match": {"operationType": "insert"}}]) as stream:
        for change in stream:
            full_doc = change["fullDocument"]
            ue_config = create_ue_config(full_doc)

            file_name = f"open5gs-ue-{full_doc['_id']}.yaml"
            file_path = os.path.join(OUTPUT_DIR, file_name)

            with open(file_path, "w") as f:
                yaml.dump(ue_config, f, sort_keys=False)

            print(f"✅ Đã tạo file: {file_path}")

if __name__ == "__main__":
    main()


"""Reconciliation never mounts a second actor's credentials or resets a journal."""
import importlib.util
import json
from pathlib import Path
import sys
from uuid import UUID

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "infra/scripts"
sys.path.insert(0, str(SCRIPTS))
SPEC = importlib.util.spec_from_file_location("bitget_managed", SCRIPTS/"bitget-managed-workers.py")
managed = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(managed)
sys.path.pop(0)


def test_different_accounts_have_disjoint_mounts_and_no_public_port(tmp_path, monkeypatch):
    instance = object.__new__(managed.Provisioner)
    instance.root = tmp_path/"private"
    instance.browser = tmp_path/"browser"
    instance.status = tmp_path/"status"
    instance.project = "synthetic"
    instance.max_containers = 10
    instance.ca = tmp_path/"ca"
    instance.image = "sha256:"+"9"*64
    calls, containers = [], {}
    def docker(action,*params,**_):
        calls.append((action,*params))
        if action=="ps":
            return "\n".join(containers)
        if action=="create":
            name=params[params.index("--name")+1]
            binds = [params[index+1].split(",") for index,item in enumerate(params) if item=="--mount"]
            mounts = [{"Source":entry[1].split("=")[1],"Destination":entry[2].split("=")[1],
                       "RW":"readonly" not in entry} for entry in binds]
            containers[name] = dict(Mounts=mounts,Config=dict(Labels={managed.LABEL:params[params.index("--label")+1].split("=")[1]},
                Cmd=list(params[params.index(instance.image)+1:]),User="10003:10003"),Image=instance.image,
                HostConfig=dict(PortBindings={},ReadonlyRootfs=True),State=dict(Running=False),
                NetworkSettings=dict(Networks={"synthetic_database":{}}))
            return ""
        if action=="inspect":
            return json.dumps([containers[params[0]]])
        if action=="network":
            containers[params[-1]]["NetworkSettings"]["Networks"][params[-2]]={}
            return ""
        if action=="start":
            containers[params[0]]["State"]["Running"]=True
            return ""
        raise AssertionError(action)
    monkeypatch.setattr(managed,"docker",docker)
    tenant=UUID(int=1)
    demo=instance.location("demo",tenant,UUID(int=2))
    live=instance.location("live",tenant,UUID(int=3))
    instance.service("demo",demo[0],demo[1],"worker")
    instance.service("live",live[0],live[1],"worker")
    instance.service("live",live[0],live[1],"worker")
    demo_create,live_create=(row for row in calls if row[0]=="create")
    assert "-p" not in demo_create and "-p" not in live_create
    assert any(str(demo[1]) in arg for arg in demo_create) and all(str(live[1]) not in arg for arg in demo_create)
    assert any(str(live[1]) in arg for arg in live_create) and all(str(demo[1]) not in arg for arg in live_create)
    assert len([row for row in calls if row[0]=="start"])==2
    next(iter(containers.values()))["Config"]["User"]="0:0"
    with pytest.raises(ValueError):
        instance.service("demo",demo[0],demo[1],"worker")

    containers.clear()
    instance.max_containers = 2
    instance.service("demo",demo[0],demo[1],"executor")
    with pytest.raises(RuntimeError, match="capacity"):
        instance.service("live",live[0],live[1],"executor")
    instance.service("demo",demo[0],demo[1],"worker")
    assert len(containers) == 2


def test_no_genesis_until_credentials_and_existing_receipt_is_reused(tmp_path, monkeypatch):
    instance = object.__new__(managed.Provisioner)
    calls=[]
    monkeypatch.setattr(instance,"active",lambda *_:None)
    monkeypatch.setattr(instance,"service",lambda *args:calls.append(args))
    scope=(UUID(int=1),UUID(int=2),UUID(int=3))
    instance.start_worker("live",*scope,tmp_path)
    assert calls==[]
    monkeypatch.setattr(instance,"active",lambda *_:(str(UUID(int=9)),1))
    directory=tmp_path/"worker"
    directory.mkdir()
    original=directory/"minimum-receipt"
    original.write_text('{"sequence":1,"digest":"preserve"}')
    instance.start_worker("live",*scope,tmp_path)
    assert calls==[("live",scope[2],tmp_path,"worker")]
    assert original.read_text()=='{"sequence":1,"digest":"preserve"}'

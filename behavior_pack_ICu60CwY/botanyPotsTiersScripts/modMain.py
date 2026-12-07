# -*- coding: utf-8 -*-
from mod.common.mod import Mod
import mod.server.extraServerApi as serverApi


@Mod.Binding(name="BotanyPotsTiers", version="1.0.3")
class BotanyPotsTiersMod(object):
    @Mod.InitServer()
    def init_server(self):
        serverApi.RegisterSystem(
            "BotanyPotsTiers",
            "BotanyPotsTiersServer",
            "botanyPotsTiersScripts.server.BotanyPotsTiersServerSystem"
        )

    @Mod.DestroyServer()
    def destroy_server(self):
        pass

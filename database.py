import motor.motor_asyncio
from config import Config

class Db:

    def __init__(self, uri, database_name):
        self._client = motor.motor_asyncio.AsyncIOMotorClient(uri)
        self.db = self._client[database_name]
        self.bot = self.db.bots
        self.userbot = self.db.userbot 
        self.col = self.db.users
        self.nfy = self.db.notify
        self.chl = self.db.channels 
        self.src = self.db.sources
        self.auto = self.db.auto
        self.prem = self.db.premium
        self.pay = self.db.payments
        self.ref = self.db.referrals
        self.txt = self.db.text_rules

    def new_user(self, id, name):
        return dict(
            id = id,
            name = name,
            ban_status=dict(
                is_banned=False,
                ban_reason="",
            ),
        )

    async def add_user(self, id, name):
        user = self.new_user(id, name)
        await self.col.insert_one(user)

    async def is_user_exist(self, id):
        user = await self.col.find_one({'id':int(id)})
        return bool(user)

    async def total_users_count(self):
        count = await self.col.count_documents({})
        return count

    async def total_users_bots_count(self):
        bcount = await self.bot.count_documents({})
        count = await self.col.count_documents({})
        return count, bcount

    async def remove_ban(self, id):
        ban_status = dict(
            is_banned=False,
            ban_reason=''
        )
        await self.col.update_one({'id': id}, {'$set': {'ban_status': ban_status}})

    async def ban_user(self, user_id, ban_reason="No Reason"):
        ban_status = dict(
            is_banned=True,
            ban_reason=ban_reason
        )
        await self.col.update_one({'id': user_id}, {'$set': {'ban_status': ban_status}})

    async def get_ban_status(self, id):
        default = dict(
            is_banned=False,
            ban_reason=''
        )
        user = await self.col.find_one({'id':int(id)})
        if not user:
            return default
        return user.get('ban_status', default)

    async def get_all_users(self):
        return self.col.find({})

    async def delete_user(self, user_id):
        await self.col.delete_many({'id': int(user_id)})

    async def get_banned(self):
        users = self.col.find({'ban_status.is_banned': True})
        b_users = [user['id'] async for user in users]
        return b_users

    async def update_configs(self, id, configs):
        await self.col.update_one({'id': int(id)}, {'$set': {'configs': configs}})

    async def get_configs(self, id):
        default = {
            'caption': None,
            'duplicate': True,
            'forward_tag': False,
            'min_size': 0,
            'max_size': 0,
            'extension': None,
            'keywords': None,
            'protect': None,
            'button': None,
            'db_uri': None,
            'filters': {
               'poll': True,
               'text': True,
               'audio': True,
               'voice': True,
               'video': True,
               'photo': True,
               'document': True,
               'animation': True,
               'sticker': True
            }
        }
        user = await self.col.find_one({'id':int(id)})
        if user:
            return user.get('configs', default)
        return default 

    async def add_bot(self, datas):
       if not await self.is_bot_exist(datas['user_id']):
          await self.bot.insert_one(datas)

    async def remove_bot(self, user_id):
       await self.bot.delete_many({'user_id': int(user_id)})

    async def get_bot(self, user_id: int):
       bot = await self.bot.find_one({'user_id': user_id})
       return bot if bot else None

    async def is_bot_exist(self, user_id):
       bot = await self.bot.find_one({'user_id': user_id})
       return bool(bot)
   
    async def add_userbot(self, datas):
       if not await self.is_userbot_exist(datas['user_id']):
          await self.userbot.insert_one(datas)

    async def remove_userbot(self, user_id):
       await self.userbot.delete_many({'user_id': int(user_id)})

    async def get_userbot(self, user_id: int):
       bot = await self.userbot.find_one({'user_id': user_id})
       return bot if bot else None

    async def is_userbot_exist(self, user_id):
       bot = await self.userbot.find_one({'user_id': user_id})
       return bool(bot)
    
    async def in_channel(self, user_id: int, chat_id: int) -> bool:
       channel = await self.chl.find_one({"user_id": int(user_id), "chat_id": int(chat_id)})
       return bool(channel)

    async def add_channel(self, user_id: int, chat_id: int, title, username):
       channel = await self.in_channel(user_id, chat_id)
       if channel:
         return False
       return await self.chl.insert_one({"user_id": user_id, "chat_id": chat_id, "title": title, "username": username})

    async def remove_channel(self, user_id: int, chat_id: int):
       channel = await self.in_channel(user_id, chat_id )
       if not channel:
         return False
       return await self.chl.delete_many({"user_id": int(user_id), "chat_id": int(chat_id)})

    async def get_channel_details(self, user_id: int, chat_id: int):
       return await self.chl.find_one({"user_id": int(user_id), "chat_id": int(chat_id)})

    async def get_user_channels(self, user_id: int):
       channels = self.chl.find({"user_id": int(user_id)})
       return [channel async for channel in channels]

    async def premium_until(self, user_id):
       user = await self.prem.find_one({"user_id": int(user_id)})
       return user["until"] if user else 0

    async def set_premium(self, user_id, until):
       await self.prem.update_one({"user_id": int(user_id)}, {"$set": {"until": until}}, upsert=True)

    async def add_payment(self, user_id, charge, days):
       if await self.get_payment(charge):
          return False
       await self.pay.insert_one({"user_id": int(user_id), "charge": charge, "days": days})
       return True

    async def get_payment(self, charge):
       return await self.pay.find_one({"charge": charge})

    async def delete_payment(self, charge):
       await self.pay.delete_one({"charge": charge})

    async def add_referral(self, new_user, referrer):
       if not await self.ref.find_one({"user_id": int(new_user)}):
          await self.ref.insert_one({"user_id": int(new_user), "by": int(referrer)})
       return await self.referral_count(referrer)

    async def referral_count(self, referrer):
       return await self.ref.count_documents({"by": int(referrer)})

    async def get_text_rules(self, user_id):
       found = await self.txt.find_one({"user_id": int(user_id)})
       return found["rules"] if found else {}

    async def set_text_rules(self, user_id, rules):
       await self.txt.update_one({"user_id": int(user_id)}, {"$set": {"rules": rules}}, upsert=True)

    async def add_source(self, user_id, chat_id, title, username):
       if await self.get_source(user_id, chat_id):
          return False
       await self.src.insert_one({"user_id": int(user_id), "chat_id": int(chat_id), "title": title, "username": username})
       return True

    async def get_source(self, user_id, chat_id):
       return await self.src.find_one({"user_id": int(user_id), "chat_id": int(chat_id)})

    async def get_sources(self, user_id):
       return [c async for c in self.src.find({"user_id": int(user_id)})]

    async def remove_source(self, user_id, chat_id):
       await self.src.delete_many({"user_id": int(user_id), "chat_id": int(chat_id)})

    async def add_rule(self, bot_id, user_id, source, target):
       rule = {"bot_id": bot_id, "user_id": user_id, "source": source, "target": target}
       if not await self.auto.find_one(dict(rule)):
          await self.auto.insert_one(rule)

    async def get_rules(self, bot_id, user_id):
       return [r async for r in self.auto.find({"bot_id": bot_id, "user_id": user_id})]

    async def get_rule_users(self, bot_id):
       return {r["user_id"] async for r in self.auto.find({"bot_id": bot_id})}

    async def remove_rule(self, bot_id, user_id, source, target):
       await self.auto.delete_many({"bot_id": bot_id, "user_id": user_id, "source": source, "target": target})

    async def remove_rules_with(self, user_id, chat_id):
       found = False
       for side in ("source", "target"):
          result = await self.auto.delete_many({"user_id": int(user_id), side: int(chat_id)})
          found = found or result.deleted_count > 0
       return found

    async def get_filters(self, user_id):
       filters = []
       filter = (await self.get_configs(user_id))['filters']
       for k, v in filter.items():
          if v == False:
            filters.append(str(k))
       return filters

    async def add_frwd(self, user_id):
       return await self.nfy.insert_one({'user_id': int(user_id)})

    async def rmve_frwd(self, user_id=0, all=False):
       data = {} if all else {'user_id': int(user_id)}
       return await self.nfy.delete_many(data)

    async def get_all_frwd(self):
       return self.nfy.find({})
  
    async def forwad_count(self):
        c = await self.nfy.count_documents({})
        return c
        
    async def is_forwad_exit(self, user):
        u = await self.nfy.find_one({'user_id': user})
        return bool(u)
        
    async def get_forward_details(self, user_id):
        defult = {
            'chat_id': None,
            'forward_id': None,
            'toid': None,
            'last_id': None,
            'limit': None,
            'msg_id': None,
            'start_time': None,
            'fetched': 0,
            'offset': 0,
            'deleted': 0,
            'total': 0,
            'duplicate': 0,
            'skip': 0,
            'filtered' :0
        }
        user = await self.nfy.find_one({'user_id': int(user_id)})
        if user:
            return user.get('details', defult)
        return defult
   
    async def set_paused(self, user_id, paused):
        await self.nfy.update_one({'user_id': int(user_id)}, {'$set': {'details.paused': paused}})

    async def update_forward(self, user_id, details):
        await self.nfy.update_one({'user_id': user_id}, {'$set': {'details': details}})
        
db = Db(Config.DATABASE_URI, Config.DATABASE_NAME)

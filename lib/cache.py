import sqlite3 as sql
import json
import xbmc
import simplejson as json
from time import time

from lib import database


class Cache:
    def delete_expired(self):
        with sql.connect(database()) as conn:
            conn.execute(f'DELETE FROM files WHERE expires <= ?', (round(time()),),)

    def delete_cache(self):
        with sql.connect(database()) as conn:
            conn.execute(f'DELETE FROM files')
        
    def get_episode_list(self, path):
        data = None

        with sql.connect(database()) as conn:
            cur = conn.execute(f'SELECT data FROM files WHERE id = ?', (path,),)
            results = cur.fetchall()
        if len(results) > 0:
            data = results[0][0]

        return data

    def insert_episode_list(self, path, res, expire_after=14400.0):
        expires_at = round(time() + expire_after)
        
        with sql.connect(database()) as conn:
            conn.execute(f'INSERT OR REPLACE INTO files (id,expires,data) VALUES (?,?,?)', (path, expires_at, res,),)
            
    def get_or_download_list(self, path):
        res = self.get_episode_list(path)
        if not res:
            res = xbmc.executeJSONRPC('{ "jsonrpc": "2.0", "method": "Files.GetDirectory",  "params": {"directory": "' + path + '", "media":"video", "properties":["title",\
            "genre","year","rating","director","trailer","tagline","plot","plotoutline","originaltitle",\
            "writer","studio","mpaa","cast","country","imdbnumber","premiered","productioncode","showlink",\
            "firstaired","showtitle","thumbnail", "season", "episode", "tag","art"]}, "id": 1 }')
            self.insert_episode_list(path, res)
        return res


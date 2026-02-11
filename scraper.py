# -*- coding: utf-8 -*-
import sys
import urllib.parse
import re
import datetime
import simplejson as json

import xbmcgui
import xbmcplugin
import xbmc
import xbmcvfs
from lib import Cache, create_tables


def get_params():
    param_string = sys.argv[2][1:]
    if param_string:
        return dict(urllib.parse.parse_qsl(param_string))
    return {}

def get_directory_files(path):
    res = Cache().get_or_download_list(path)
    files = json.loads(res).get("result")
    return files

def get_episode_details(path, filepath):
    files = get_directory_files(path)

    info = {}
    for file in files['files']:
        if file['file'] == filepath:
            info = file
        
    if info:
        title = info['title']
        liz = xbmcgui.ListItem(title, offscreen=True)
        tags = liz.getVideoInfoTag()
        tags.setTitle(title)
        tags.setYear(info['year'])
        tags.setRatings(info['rating'])
        tags.setPlotOutline(info['plotoutline'])
        tags.setPlot(info['plot'])
        tags.setGenres(info['genre'])
        tags.setOriginalTitle(info['originaltitle'])
        tags.setTagLine(info['tagline'])
        tags.setMpaa(info['mpaa'])
        tags.setTrailer(info['trailer'])
        tags.setCountries(info['country'])
        tags.setIMDBNumber(info['imdbnumber'])
        tags.setProductionCode(info['productioncode'])
        tags.setShowLinks(info['showlink'])
        tags.setWriters(info['writer'])
        tags.setDirectors(info['director'])
        tags.setStudios(info['studio'])
        tags.setPremiered(info['premiered'])
        tags.setFirstAired(info['firstaired'])
        tags.setCast(info['cast'])
        tags.setTags(info['tag'])
        for key, val in info['art'].items():
            tags.addAvailableArtwork(val, key)

        xbmcplugin.setResolvedUrl(handle=plugin_handle, succeeded=True, listitem=liz)

def sendJSON(method, json_params = {}):
    #This the generated JSON-RPC query code
    params = json.dumps({"jsonrpc":"2.0",
                         "method": method,
                         "params": json_params,
                         "id":0})

    #Response data is a binary string and I want to read it easily
    responseObject = xbmc.executeJSONRPC(params)
    return json.loads(responseObject).get("result")

class MyFileDialog:
    def __init__(self):
        self.dialog = xbmcgui.Dialog()
        self.list = []
        self.history = []
        self.cache = []
        self.head = ''
        self.path = ''
        
    def browse(self, head, path):
        self.head = head
        ret = None
        while ret == None:
            if path == '..':
                #back
                self.history.pop(-1)
                self.cache.pop(-1)
                if len(self.history) < 1:
                    break;
                path = self.history.pop(-1)
                files = self.cache.pop(-1)
            else:
                self.history.append(path)
                files = get_directory_files(path)
                self.cache.append(files)

            self.list.clear()
            for file in files['files']:
                liz = xbmcgui.ListItem(file['label'], path=file['file'], offscreen=True)
                liz.setArt({'thumb': file['thumbnail'], 'icon': file['thumbnail']})
                tags = liz.getVideoInfoTag()
                info = file
                tags.setTitle(info['title'])
                for key, val in info['art'].items():
                    tags.addAvailableArtwork(val, key)
                liz.setInfo('video', tags)
                liz.setIsFolder(file['filetype'] == 'directory')
                self.list.append(liz)
            index = self.select(path, self.list)
            if index >= 0:
                select = files['files'][index]
            else:
                # back
                select = {'filetype': 'directory', 'file': '..'}
                
            if select['filetype'] == 'directory':
                path = select['file']
            else:
                ret = path + '|' + select['file']
        return ret
    def select(self, path, list):
        return self.dialog.select(self.head, self.list)
        
if __name__ == '__main__':

    params = get_params()
    plugin_handle = int(sys.argv[1])
    action = params.get('action')
    #initialize DB
    create_tables()
    
    # cache warming
    cache = Cache()
    cache.delete_expired()

    if action == 'find':
        title = params['title']
        year = params.get('year', 'not specified')
        xbmc.log(f'Find video with title "{title}" from year {year}', xbmc.LOGDEBUG)
        #dialog = xbmcgui.Dialog()
        #path = dialog.browse(0, 'Select movie folder', 'video', '', True, True, 'addons://sources/video/')
        ret = MyFileDialog().browse('Select movie file', 'addons://sources/video/')
        if ret != None:
            path, filepath = ret.split('|')
            files = get_directory_files(path)
            for file in files['files']:
                if file['file'] == filepath:
                    liz = xbmcgui.ListItem(file['title'], offscreen=True)
                    liz.setArt({'thumb': file['thumbnail']})
                    liz.setProperty('relevance', '1.0')
                    url = ret
                    xbmcplugin.addDirectoryItem(handle=plugin_handle, url=url, listitem=liz, isFolder=True)

    elif action == 'getdetails':
            path, filepath = params['url'].split('|')
            info = None
            files = get_directory_files(path)
            for file in files['files']:
                if file['file'] == filepath:
                    info = file

            if info:
                title = info['title']

                url = path;
                liz = xbmcgui.ListItem(title, offscreen=True)
                tags = liz.getVideoInfoTag()
                tags.setTitle(title)
                tags.setYear(info['year'])
                tags.setRatings(info['rating'])
                tags.setPlotOutline(info['plotoutline'])
                tags.setPlot(info['plot'])
                tags.setGenres(info['genre'])
                tags.setOriginalTitle(info['originaltitle'])
                tags.setTagLine(info['tagline'])
                tags.setMpaa(info['mpaa'])
                tags.setTrailer(info['trailer'])
                tags.setCountries(info['country'])
                tags.setIMDBNumber(info['imdbnumber'])
                tags.setProductionCode(info['productioncode'])
                tags.setShowLinks(info['showlink'])
                tags.setWriters(info['writer'])
                tags.setDirectors(info['director'])
                tags.setStudios(info['studio'])
                tags.setPremiered(info['premiered'])
                tags.setFirstAired(info['firstaired'])
                tags.setCast(info['cast'])
                tags.setTags(info['tag'])
                for key, val in info['art'].items():
                    tags.addAvailableArtwork(val, key)

                liz.setAvailableFanart([{'image': info['art']['thumb']}])
                xbmcplugin.setResolvedUrl(handle=plugin_handle, succeeded=True, listitem=liz)
    elif action is not None:
        xbmc.log(f'Action "{action}" not implemented', xbmc.LOGDEBUG)

xbmcplugin.endOfDirectory(plugin_handle)

    

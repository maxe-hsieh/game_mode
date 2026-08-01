import appModuleHandler
from buildVersion import version
import api
import speech
from keyboardHandler import KeyboardInputGesture
import re
import tones
from threading import Thread


oldSpeak = speech.speech.speak

class AppModule(appModuleHandler.AppModule):
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		if version >= '2024.2':
			speech.speech.pre_speech.register(self.pre_speech)
		else:
			pass
			#speech.speech.speak = self.speak
		
	
	def terminate(self):
		if version >= '2024.2':
			speech.speech.pre_speech.unregister(self.pre_speech)
		else:
			pass
			#speech.speech.speak = oldSpeak
		
	
	def pre_speech(self, speechSequence, *args, **kwargs):
		fg = api.getForegroundObject()
		if not fg or fg.appModule.appName != 'bloodwar':
			return
		
		s = ''.join(filter(lambda obj: isinstance(obj, str), speechSequence))
		match = re.match('^\d{1,3} percent$', s)
		if match:
			KeyboardInputGesture.fromName('w').send()
			return
		
		match = re.search('about (\d+) feet away', s)
		if not match:
			return
		
		distence = int(match.group(1))
		s = s.replace('off ', '')
		pan = 0
		if 'straight' in s:
			if 'left' in s:
				pan = -100
			elif 'right' in s:
				pan = 100
			
		elif 'very slightly to the left' in s:
			pan = -20
		elif 'very slightly to the right' in s:
			pan = 20
		elif 'slightly to the left' in s:
			pan = -40
		elif 'slightly to the right' in s:
			pan = 40
		elif 'a little ways to the left' in s:
			pan = -60
		elif 'a little ways to the right' in s:
			pan = 60
		elif 'a ways to the left' in s:
			pan = -70
		elif 'a ways to the right' in s:
			pan = 70
		elif 'a fair distance to the left' in s:
			pan = -80
		elif 'a fair distance to the right' in s:
			pan = 80
		elif 'far to the left' in s:
			pan = -90
		elif 'far to the right' in s:
			pan = 90
		else:
			return
		
		self.beepScale(27 - distence, pan)
	
	def beepScale(self, n, pan):
		pitch = 442*2**(n/12)
		if pitch < 110.5:
			pitch = 110.5
		
		if -100 <= pan <= 100:
			pan = int(pan*0.5)
			if pan < 0:
				self.beep(pitch, 100, 50, 50-pan*-1)
			elif pan > 0:
				self.beep(pitch, 100, 50-pan, 50)
			else:
				self.beep(pitch, 100)
			
		
	
	def beep(self, *args, **kwargs):
		Thread(target=tones.beep, args=args, kwargs=kwargs).start()
	
	def speak(self, speechSequence, *args, **kwargs):
		speechSequence = self.filter_speechSequence(speechSequence)
		oldSpeak(speechSequence, *args, **kwargs)
	

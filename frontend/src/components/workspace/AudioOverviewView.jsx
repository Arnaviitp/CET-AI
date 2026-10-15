import React, { useState, useEffect } from 'react';
import { 
  Play, 
  Pause, 
  RotateCcw, 
  Headphones, 
  Gauge
} from 'lucide-react';

export default function AudioOverviewView({ audioOverview, notebookTitle }) {
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [playbackSpeed, setPlaybackSpeed] = useState(1);

  const durationSec = 195; // 3 min 15 sec simulation

  useEffect(() => {
    let interval = null;
    if (isPlaying) {
      interval = setInterval(() => {
        setCurrentTime(prev => {
          if (prev >= durationSec) {
            setIsPlaying(false);
            return 0;
          }
          return prev + 1 * playbackSpeed;
        });
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [isPlaying, playbackSpeed]);

  if (!audioOverview) {
    return (
      <div className="studio-empty-state">
        <Headphones size={36} className="text-muted" />
        <p>No audio overview synthesized for this notebook yet.</p>
      </div>
    );
  }

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs < 10 ? '0' : ''}${secs}`;
  };

  const togglePlay = () => {
    setIsPlaying(!isPlaying);
  };

  const handleSeek = (e) => {
    const newTime = parseFloat(e.target.value);
    setCurrentTime(newTime);
  };

  const handleSpeedChange = () => {
    const speeds = [1, 1.25, 1.5];
    const nextIdx = (speeds.indexOf(playbackSpeed) + 1) % speeds.length;
    setPlaybackSpeed(speeds[nextIdx]);
  };

  return (
    <div className="audio-overview-container animate-fade-in">
      {/* Audio Player Card */}
      <div className="audio-player-card card glass-dark">
        <div className="player-top-row">
          <div className="player-brand-badge">
            <span className="dot-pulse"></span>
            <span>AI Spoken Audio Overview</span>
          </div>
          <span className="badge badge-gold font-mono">Edge-TTS Neural</span>
        </div>

        <h3 className="player-title">{audioOverview.title || notebookTitle}</h3>
        <p className="player-speakers font-mono text-xs text-light">
          Voices: {audioOverview.speaker || 'Academic Cohort'}
        </p>

        {/* Scrub Bar */}
        <div className="player-scrub-section">
          <input
            type="range"
            min="0"
            max={durationSec}
            value={currentTime}
            onChange={handleSeek}
            className="player-seek-slider"
          />
          <div className="player-time-row font-mono text-xs">
            <span>{formatTime(currentTime)}</span>
            <span>{formatTime(durationSec)}</span>
          </div>
        </div>

        {/* Controls */}
        <div className="player-controls-row">
          <button 
            className="speed-btn font-mono"
            onClick={handleSpeedChange}
            title="Change playback speed"
          >
            <Gauge size={13} className="inline-icon" />
            <span>{playbackSpeed}x</span>
          </button>

          <button 
            className="btn btn-gold player-play-btn"
            onClick={togglePlay}
            aria-label={isPlaying ? 'Pause audio' : 'Play audio'}
          >
            {isPlaying ? <Pause size={22} /> : <Play size={22} />}
          </button>

          <button 
            className="btn btn-ghost btn-sm text-light"
            onClick={() => setCurrentTime(0)}
            title="Rewind to start"
          >
            <RotateCcw size={16} />
          </button>
        </div>
      </div>

      {/* Spoken Transcript Card */}
      <div className="transcript-card card">
        <div className="card-badge-header">
          <Headphones size={16} className="text-navy" />
          <h4 className="card-subheading">Spoken Dialogue Transcript</h4>
        </div>
        <div className="transcript-dialogue-list">
          {audioOverview.script?.split('\n\n').map((line, idx) => {
            const isHost = line.includes('[Host') || line.includes('[Priya');
            const [speaker, ...contentParts] = line.split(':');
            const content = contentParts.join(':');

            return (
              <div key={idx} className={`transcript-bubble ${isHost ? 'host-bubble' : 'guest-bubble'}`}>
                <div className="transcript-speaker font-bold text-xs">
                  {speaker?.replace(/\[|\]/g, '') || 'Speaker'}
                </div>
                <p className="transcript-text">{content || line}</p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

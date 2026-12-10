/*
  This Source Code Form is subject to the terms of the Mozilla Public
  License, v. 2.0. If a copy of the MPL was not distributed with this
  file, You can obtain one at http://mozilla.org/MPL/2.0/.
*/

#include "vecindad.h"

#include "psx/archive.h"
#include "psx/mem.h"

//Scene timeline, in chart steps (same moments as the original script.lua / XD events)
#define VEC_POV_START     640 //Switch to the POV view, BF hidden
#define VEC_POV_END       895 //Back to the courtyard
#define VEC_BARS_START    895 //Cinematic bars slide in
#define VEC_BARS_END     1439 //Cinematic bars slide out
#define VEC_BLACK_START  1954 //Game view goes black (end of the song)

#define VEC_BAR_H          20 //Cinematic bar height in pixels (0 = no bars)
#define VEC_BAR_SLIDE      12 //Steps the bars take to slide in / out
#define VEC_FLASH_STEPS    18 //Steps a white flash takes to fade out
#define VEC_FLASH_MAX     200 //Peak flash brightness (0-255)

#define VEC_HIDE_BF         1 //1 = move BF off screen during the POV (uses Character x / focus_x)
#define VEC_BF_OFFSET FIXED_DEC(1200,1)

//White flashes happen at these steps
static const s32 vec_flash_steps[] = {640, 895, 1439};

//Stage background structure
typedef struct
{
	//Stage background base structure
	StageBack back;
	
	//Textures (both backgrounds share the same VRAM slot, the POV one is re-uploaded on demand)
	IO_Data arc_back;
	Gfx_Tex tex_back0;
	
	//Scene state
	u8 pov;         //0 = courtyard, 1 = POV
	u8 bf_hidden;   //BF currently moved off screen
} Back_Vecindad;

//Stage functions
void Back_Vecindad_Tick(StageBack *back)
{
	Back_Vecindad *this = (Back_Vecindad*)back;
	
	//Check which scene should be showing
	s32 step = stage.song_step;
	u8 pov = (step >= VEC_POV_START && step < VEC_POV_END) ? 1 : 0;
	
	if (pov != this->pov)
	{
		//Swap the background texture (same VRAM slot, so just upload the other one)
		this->pov = pov;
		Gfx_LoadTex(&this->tex_back0, Archive_Find(this->arc_back, pov ? "back1.tim" : "back0.tim"), 0);
	}
	
	#if VEC_HIDE_BF
		//BF is not visible in the POV: slide him off screen, and cancel it out of the camera focus
		if (stage.player != NULL)
		{
			if (pov && !this->bf_hidden)
			{
				stage.player->x += VEC_BF_OFFSET;
				stage.player->focus_x -= VEC_BF_OFFSET;
				this->bf_hidden = 1;
			}
			else if (!pov && this->bf_hidden)
			{
				stage.player->x -= VEC_BF_OFFSET;
				stage.player->focus_x += VEC_BF_OFFSET;
				this->bf_hidden = 0;
			}
		}
	#endif
}

void Back_Vecindad_DrawFG(StageBack *back)
{
	Back_Vecindad *this = (Back_Vecindad*)back;
	s32 step = stage.song_step;
	
	static const RECT bg_src = {0, 0, 255, 191};
	static const RECT screen = {0, 0, SCREEN_WIDTH, SCREEN_HEIGHT};
	
	//White flashes
	for (u8 i = 0; i < (sizeof(vec_flash_steps) / sizeof(vec_flash_steps[0])); i++)
	{
		s32 d = step - vec_flash_steps[i];
		if (d >= 0 && d < VEC_FLASH_STEPS)
		{
			u8 col = ((VEC_FLASH_STEPS - d) * VEC_FLASH_MAX) / VEC_FLASH_STEPS;
			Gfx_BlendRect(&screen, col, col, col, 1);
			break;
		}
	}
	
	//Cinematic bars (slide in at VEC_BARS_START, slide out at VEC_BARS_END)
	#if VEC_BAR_H > 0
		s32 amt;
		if (step < VEC_BARS_START)
			amt = 0;
		else if (step < VEC_BARS_END)
			amt = step - VEC_BARS_START;
		else
			amt = VEC_BAR_SLIDE - (step - VEC_BARS_END);
		if (amt > VEC_BAR_SLIDE)
			amt = VEC_BAR_SLIDE;
		
		if (amt > 0)
		{
			s16 h = (VEC_BAR_H * amt) / VEC_BAR_SLIDE;
			RECT bar_top = {0, 0, SCREEN_WIDTH, h};
			RECT bar_bot = {0, SCREEN_HEIGHT - h, SCREEN_WIDTH, h};
			Gfx_DrawTexCol(&this->tex_back0, &bg_src, &bar_top, 0, 0, 0);
			Gfx_DrawTexCol(&this->tex_back0, &bg_src, &bar_bot, 0, 0, 0);
		}
	#endif
	
	//End of song: game view hidden
	if (step >= VEC_BLACK_START)
		Gfx_DrawTexCol(&this->tex_back0, &bg_src, &screen, 0, 0, 0);
}

void Back_Vecindad_DrawBG(StageBack *back)
{
	Back_Vecindad *this = (Back_Vecindad*)back;
	
	//Slow parallax so the whole picture always covers the screen
	fixed_t fx = stage.camera.x / 2;
	fixed_t fy = stage.camera.y / 2;
	
	//The texture is 256x192, drawn at ~2x (courtyard or POV, whichever is uploaded)
	RECT bg_src = {0, 0, 255, 191};
	RECT_FIXED bg_dst = {
		FIXED_DEC(-260,1) - fx,
		FIXED_DEC(-210,1) - fy,
		FIXED_DEC(520,1),
		FIXED_DEC(390,1)
	};
	
	Stage_DrawTex(&this->tex_back0, &bg_src, &bg_dst, stage.camera.bzoom);
}

void Back_Vecindad_Free(StageBack *back)
{
	Back_Vecindad *this = (Back_Vecindad*)back;
	
	//Free the archive (kept in memory for the POV swap)
	Mem_Free(this->arc_back);
	
	//Free structure
	Mem_Free(this);
}

StageBack *Back_Vecindad_New(void)
{
	//Allocate background structure
	Back_Vecindad *this = (Back_Vecindad*)Mem_Alloc(sizeof(Back_Vecindad));
	if (this == NULL)
		return NULL;
	
	//Set background functions
	this->back.tick = Back_Vecindad_Tick;
	this->back.draw_fg = Back_Vecindad_DrawFG;
	this->back.draw_md = NULL;
	this->back.draw_bg = Back_Vecindad_DrawBG;
	this->back.free = Back_Vecindad_Free;
	
	//Scene state
	this->pov = 0;
	this->bf_hidden = 0;
	
	//Load background textures (start on the courtyard, keep the archive for the POV)
	this->arc_back = IO_Read("\\WEEK4\\BACK.ARC;1");
	Gfx_LoadTex(&this->tex_back0, Archive_Find(this->arc_back, "back0.tim"), 0);
	
	return (StageBack*)this;
}

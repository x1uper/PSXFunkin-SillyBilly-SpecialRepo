/*
  This Source Code Form is subject to the terms of the Mozilla Public
  License, v. 2.0. If a copy of the MPL was not distributed with this
  file, You can obtain one at http://mozilla.org/MPL/2.0/.
*/

#include "tubbyland.h"

#include "psx/archive.h"
#include "psx/mem.h"

//Stage background structure
typedef struct
{
	//Stage background base structure
	StageBack back;
	
	//Textures
	Gfx_Tex tex_back0; //Tubbyland background
} Back_Tubbyland;

//Stage functions
void Back_Tubbyland_Tick(StageBack *back)
{
	(void)back; //Nothing to tick (yet)
}

void Back_Tubbyland_DrawBG(StageBack *back)
{
	Back_Tubbyland *this = (Back_Tubbyland*)back;
	
	//Slow parallax so the whole picture always covers the screen
	fixed_t fx = stage.camera.x / 2;
	fixed_t fy = stage.camera.y / 2;
	
	//The texture is 256x192, drawn at ~2x
	RECT bg_src = {0, 0, 255, 191};
	RECT_FIXED bg_dst = {
		FIXED_DEC(-260,1) - fx,
		FIXED_DEC(-210,1) - fy,
		FIXED_DEC(520,1),
		FIXED_DEC(390,1)
	};
	
	Stage_DrawTex(&this->tex_back0, &bg_src, &bg_dst, stage.camera.bzoom);
}

void Back_Tubbyland_Free(StageBack *back)
{
	Back_Tubbyland *this = (Back_Tubbyland*)back;
	
	//Free structure
	Mem_Free(this);
}

StageBack *Back_Tubbyland_New(void)
{
	//Allocate background structure
	Back_Tubbyland *this = (Back_Tubbyland*)Mem_Alloc(sizeof(Back_Tubbyland));
	if (this == NULL)
		return NULL;
	
	//Set background functions
	this->back.tick = Back_Tubbyland_Tick;
	this->back.draw_fg = NULL;
	this->back.draw_md = NULL;
	this->back.draw_bg = Back_Tubbyland_DrawBG;
	this->back.free = Back_Tubbyland_Free;
	
	//Load background textures
	IO_Data arc_back = IO_Read("\\WEEK2\\BACK.ARC;1");
	Gfx_LoadTex(&this->tex_back0, Archive_Find(arc_back, "back0.tim"), 0);
	Mem_Free(arc_back);
	
	return (StageBack*)this;
}

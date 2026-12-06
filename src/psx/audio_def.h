#pragma once

#define XA_LENGTH(x) (((u64)(x) * 75) / 100 * IO_SECT_SIZE) //Centiseconds to sectors in bytes (w)

typedef struct
{
	XA_File file;
	u32 length;
} XA_TrackDef;

static const XA_TrackDef xa_tracks[] = {
	//MENU.XA
	{XA_Menu, XA_LENGTH(11295)}, //XA_GettinFreaky
	{XA_Menu, XA_LENGTH(3840)},  //XA_GameOver
	//WEEK1A.XA
	{XA_Week1A, XA_LENGTH(37400)}, //XA_Bopeebo / SillyBilly placeholder
	{XA_Week1A, XA_LENGTH(37400)}, //XA_Fresh placeholder
	//WEEK1B.XA
	{XA_Week1B, XA_LENGTH(37400)}, //XA_Dadbattle placeholder
	{XA_Week1B, XA_LENGTH(37400)}, //XA_Tutorial placeholder
	//WEEK2A.XA
	{XA_Week2A, XA_LENGTH(22230)}, //XA_Nocturnal
};

static const char *xa_paths[] = {
	"\\SONGS\\MENU.MUS;1",   //XA_Menu
	"\\SONGS\\WEEK1A.MUS;1", //XA_Week1A
	"\\SONGS\\WEEK1B.MUS;1", //XA_Week1B
	"\\SONGS\\WEEK2A.MUS;1", //XA_Week2A
	NULL,
};
